package de.tum.bgu.msm.models.realEstate.pricing;

import de.tum.bgu.msm.container.DataContainer;
import de.tum.bgu.msm.data.dwelling.Dwelling;
import de.tum.bgu.msm.data.dwelling.DwellingType;
import de.tum.bgu.msm.data.dwelling.StructuralVacancy;
import de.tum.bgu.msm.models.AbstractModel;
import de.tum.bgu.msm.properties.Properties;
import de.tum.bgu.msm.utils.SiloUtil;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

import java.io.File;
import java.io.PrintWriter;
import java.util.*;

/**
 * Updates prices of dwellings based on current demand
 * Author: Rolf Moeckel, PB Albuquerque
 * Created on 24 Febuary 2010 in Santa Fe
 **/
public final class PricingModelImpl extends AbstractModel implements PricingModel {

    private final static Logger logger = LogManager.getLogger(PricingModelImpl.class);
    private final PricingStrategy strategy;
    private final boolean afterEventModels;

    public PricingModelImpl(DataContainer dataContainer, Properties properties, PricingStrategy strategy, Random rnd) {
        super(dataContainer, properties, rnd);
        this.afterEventModels = properties.realEstate.pricingAfterEventModels;
        this.strategy = strategy;
    }

    private Map<DwellingType, Map<Integer, Integer>> changeRateDistribution;
    private PrintWriter priceWriter;
    /**
     * Baltimore 2026-11-26e: observed yearly change of the real monthly housing cost by dwelling type (pricing.observed.index.file:
     * year,type,factor). In the years of the file the price of every dwelling of the type is multiplied by the factor instead of the
     * vacancy rule. Why: the rule's slopes are the stock ones (-10 / -1 / -0.1 around the structural vacancy, cap 10 % a year); with the
     * vacant stock falling from 3.2 % to 1.3 % they raised real prices by 4-8 % a year (SFD +59 % 2016-2023, 74 % of the dwellings at
     * the cap in 2023; Maryland dwellings of $3,000 or more a month in 2024: 30 % against 6.7 % in the ACS), while the observed real
     * cost was flat (ACS PUMS five-year files 2013-17 to 2020-24, Maryland, 2016 $: mean 1,588 -> 1,515). Years outside the file use
     * the vacancy rule as before.
     */
    private final Map<String, Double> observedIndex = new java.util.HashMap<>();   // "year|type" -> factor

    @Override
    public void setup() {

        priceWriter = SiloUtil.openFileForSequentialWriting(properties.main.baseDirectory +
                "/scenOutput/" +
                properties.main.scenarioName +
                "/pricingModel.csv", false);

        priceWriter.println("year,type,rate_bin,count");
        final String file = properties.realEstate.pricingIndexFile;
        if (file != null && !file.isEmpty()) {
            try (java.io.BufferedReader r = new java.io.BufferedReader(new java.io.FileReader(properties.main.baseDirectory + file))) {
                final List<String> h = java.util.Arrays.asList(r.readLine().trim().split(","));
                final int iy = h.indexOf("year"), it = h.indexOf("type"), ifa = h.indexOf("factor");
                if (iy < 0 || it < 0 || ifa < 0) throw new RuntimeException(file + ": needs columns year,type,factor");
                String l;
                while ((l = r.readLine()) != null) {
                    if (l.trim().isEmpty()) continue;
                    final String[] c = l.split(",");
                    observedIndex.put(c[iy].trim() + "|" + c[it].trim(), Double.parseDouble(c[ifa].trim()));
                }
            } catch (java.io.IOException e) {
                throw new RuntimeException("Could not read " + file, e);
            }
            logger.info("  Pricing: observed real cost index by year and dwelling type (pricing.observed.index.file = " + file + ", " + observedIndex.size() + " rows); vacancy rule in other years");
        }

    }

    @Override
    public void prepareYear(int year) {

        changeRateDistribution = new LinkedHashMap<>();
        for (DwellingType type : dataContainer.getRealEstateDataManager().getDwellingTypes().getTypes()) {
            changeRateDistribution.put(type, new LinkedHashMap<>());
        }
    }

    @Override
    public void endYear(int year) {
        updateRealEstatePrices(year);
        changeRateDistribution.keySet().forEach(type-> {
            changeRateDistribution.get(type).keySet().forEach(x -> {
                priceWriter.println(year + "," + type.toString() + "," + x + "," + changeRateDistribution.get(type).get(x));
            });
            });
        priceWriter.flush();
    }

    /** Baltimore 2026-11-17: true when the price update runs after the end-of-year pass of the population control (Simulator) */
    public boolean runsAfterEventModels() { return afterEventModels; }

    @Override
    public void endSimulation() {
        priceWriter.close();
    }

    private void updateRealEstatePrices(int year) {
        // updated prices based on current demand
        logger.info("  Updating real-estate prices at the end of " + year);

        // get vacancy rate
        double[][] vacRate = dataContainer.getRealEstateDataManager().getVacancyRateByTypeAndRegion();
        List<DwellingType> dwellingTypes = dataContainer.getRealEstateDataManager().getDwellingTypes().getTypes();
//        HashMap<String, Integer> priceChange = new LinkedHashMap<>();

        double[] globalVacRate = dataContainer.getRealEstateDataManager().getAverageVacancyByDwellingType();
        int[] cnt = new int[dwellingTypes.size()];
        double[] sumOfPrices = new double[dwellingTypes.size()];
        for (Dwelling dd: dataContainer.getRealEstateDataManager().getDwellings()) {
            if (!strategy.isPriceUpdateAllowed(dd)) {
                continue;
            }
            int dto = dwellingTypes.indexOf(dd.getType());
            int currentPrice = dd.getPrice();
            int region = dataContainer.getGeoData().getZones().get(dd.getZoneId()).getRegion().getId();
            double vacancyRateAtThisRegion = vacRate[dto][region];
            float structuralVacancyRate = StructuralVacancy.rate(region, dd.getType());   // Baltimore 2026-11-17: by region when structural.vacancy.file is set
            double changeRate;
            final Double observed = observedIndex.isEmpty() ? null : observedIndex.get(year + "|" + dd.getType().toString());   // 2026-11-26e
            if (observed != null) {
                changeRate = observed;
            } else
            if (vacancyRateAtThisRegion == 0) {
                changeRate = strategy.getPriceChangeRate(globalVacRate[dto], structuralVacancyRate);
            } else {
                changeRate = strategy.getPriceChangeRate(vacancyRateAtThisRegion, structuralVacancyRate);
            }


            int changeRateInt = (int) Math.round((changeRate - 1) * 100);

            Map<Integer, Integer> changeRatesForThisType = changeRateDistribution.get(dd.getType());
            changeRatesForThisType.putIfAbsent(changeRateInt, 0);
            changeRatesForThisType.put(changeRateInt, changeRatesForThisType.get(changeRateInt)+1);

            double newPrice = currentPrice * changeRate;

            if (dd.getId() == SiloUtil.trackDd) {
                SiloUtil.trackWriter.println("The monthly costs of dwelling " +
                        dd.getId() + " was changed from " + currentPrice + " to " + newPrice +
                        " (in constant currency value without inflation).");
            }
            dd.setPrice((int) (newPrice + 0.5));
            cnt[dto]++;
            sumOfPrices[dto] += newPrice;

//            String token = dto+"_"+vacRate[dto][region]+"_"+currentPrice+"_"+newPrice;
//            if (priceChange.containsKey(token)) {
//                priceChange.put(token, (priceChange.get(token) + 1));
//            } else {
//                priceChange.put(token, 1);
//            }

        }
        double[] averagePrice = new double[dwellingTypes.size()];
        logger.info("Updated average real-estate prices by dwelling type:");
        for (DwellingType dt: dwellingTypes) {
            int dto = dwellingTypes.indexOf(dt);
            averagePrice[dto] = sumOfPrices[dto] / cnt[dto];
            logger.info(dt + ": " + averagePrice[dto]);
        }
        dataContainer.getRealEstateDataManager().setAvePriceByDwellingType(averagePrice);
    }
}
