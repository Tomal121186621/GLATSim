package de.tum.bgu.msm.models;

import de.tum.bgu.msm.container.DataContainer;
import de.tum.bgu.msm.data.dwelling.Dwelling;
import de.tum.bgu.msm.data.geo.MstmZone;
import de.tum.bgu.msm.data.Zone;
import de.tum.bgu.msm.data.household.Household;
import de.tum.bgu.msm.data.person.Person;
import de.tum.bgu.msm.events.impls.person.LicenseEvent;
import de.tum.bgu.msm.models.demography.driversLicense.DriversLicenseModel;
import de.tum.bgu.msm.properties.Properties;
import de.tum.bgu.msm.utils.SiloUtil;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.util.*;

/**
 * Baltimore 2026 (2026-11-15b): driver's licences in the forecast years follow the Maryland age profile of the corrected base
 * (input_build/carfix_1115), replacing DriversLicenseModelImpl (Munich default odds for unlicensed persons 18+, so that the licence
 * rate went back to about 0.95 after 2016 and ages 16-17 fell to 0). Used only when drivers.license.targets.file is set
 * (ModelBuilderMstm); unset = DriversLicenseModelImpl, the runs of record unchanged.
 *
 * Target P(a, area): licence rate by age band and area (file: area,age_from,age_to,target[,source]; area = city (24510), study
 * (24003, 24005, 24013, 24025, 24027), rest (other Maryland counties), outside (zones outside Maryland; rest when absent)),
 * interpolated by single year of age: linear between the band mid-points (open last band: mid-point age_from + 5), the first segment
 * extended down to the first age of the table, constant above the last mid-point, clipped to [0, 1]; P = 0 below the first age.
 *
 * Yearly step (endYear, after all events of the year, so ages are those reached in the year): an unlicensed person of age a obtains a
 * licence with the cohort hazard h(a) = max(0, (P(a) - P(a-1)) / (1 - P(a-1))). Nobody loses a licence (persons leave only by death or
 * out-migration). In-migrants (checkLicenseCreation, called by InOutMigrationImpl after the household is placed): licence drawn at
 * P(age, area) of the destination; they are skipped by the step of the same year. No LicenseEvents are created.
 *
 * 2026-11-22a (drivers.license.propensity.file set; unset = as above): WHO obtains the licences of a cell follows a propensity
 * estimated on the same RTS 2017-18 estimation half (cell fixed effects, file variable,value with employed, student, female, ln_inc =
 * ln(max(household income, 5000) / 50000)). Per cell (area x single year of age) the expected number of new licences stays
 * h(a) x unlicensed persons; person i obtains one with p_i = logistic(alpha_cell + b.x_i), alpha_cell solved so that sum p_i equals
 * that number. In-migrants: p = logistic(logit P(age, area) + b.x_i - mean b.x of the cell). The cell rates (targets) are unchanged;
 * only the licence-employment (and income) association of the survey is kept, which the uniform hazard lost year by year.
 *
 * 2026-11-22b (drivers.license.allocation=employed_first; unset = as above): rule-based alternative to the propensity. Per cell the
 * number of new licences is h(a) x unlicensed persons (stochastic rounding); they go to the cell's unlicensed EMPLOYED persons first
 * (random order), the remainder to the others (random order). In-migrants: with e = employed share and P = P(age, area) of the cell,
 * an employed in-migrant is licensed with min(1, P / e), another with max(0, (P - e) / (1 - e)) (the same rule in expectation).
 * Takes precedence over drivers.license.propensity.file.
 *
 * 2026-11-26c (drivers.license.inmigrants=keep; unset or draw = as above): an in-migrant keeps the licence of the resident it was
 * copied from instead of the person-by-person draw at P(age, area). The draw made licences independent within the household (and,
 * with employed_first, took them from in-migrants out of work): 17 % of the one-person households formed since 2016 had no licence
 * holder in 2024 against 9 % in the base year, and the car ownership model with licence terms then gave them no car (Maryland
 * households without a car 8.7 % -> 10.1 %, ACS 8.7 %; test oos_cartest_s1). The copied household is a resident household, so the
 * licences of its members, their employment and the household's size stay as observed together.
 *
 * 2026-11-26 (drivers.license.allocation=score; needs drivers.license.propensity.file, which may now carry cars0, cars1, cars3 =
 * household cars 0 / 1 / 3+, reference 2): licence holding of every year is allocated by a score. Why: with the rules above the
 * survey's licence-car association is lost over the forecast years (Maryland persons 16+ in zero-car households: 57 % licensed in the
 * 2016 base, 78 % in 2024; RTS 2017-18 39 %), because cars change every year without regard to licences and a licence, once held, stays.
 * Yearly step: per cell (area x single year of age) the number of licence holders is round(P(age, area) x persons of the cell), the cell
 * rates of the targets as before; they are the persons with the highest score s_i = b.x_i + e_i, where e_i is a logistic term fixed
 * for the person (from the person id, no random draw), so a person's licence changes only when the covariates change (employment,
 * student, household income, household cars) or the cell's rate does. A licence can therefore be lost, e.g. when the household gives up
 * its cars; in the cross-section this reproduces the survey's licence shares by household cars. In-migrants are drawn as with the
 * propensity and take part in the allocation of the same year. Takes precedence over employed_first.
 */
public class DriversLicenseModelMd extends AbstractModel implements DriversLicenseModel {

    private static final Logger logger = LogManager.getLogger(DriversLicenseModelMd.class);
    public static final String AREA_CITY = "city", AREA_STUDY = "study", AREA_REST = "rest", AREA_OUTSIDE = "outside";
    private static final Set<Integer> STUDY = new HashSet<>(Arrays.asList(24003, 24005, 24013, 24025, 24027));
    private static final int MAX_AGE = 120;

    private final String file;
    private final Map<String, double[]> profile = new HashMap<>();   // area -> P by single year of age 0..MAX_AGE
    private int firstAge = Integer.MAX_VALUE;
    private final Set<Integer> inmigrantsThisYear = new HashSet<>();
    // 2026-11-22a: within-cell propensity (null = uniform hazard, as before)
    private final String propensityFile = de.tum.bgu.msm.models.resloc.ReslocProperties.path("drivers.license.propensity.file", null);
    private double bEmployed, bStudent, bFemale, bLnInc, bCars0, bCars1, bCars3;
    private final Map<String, double[]> cellXb = new HashMap<>();   // area|age -> {sum b.x, n} at the start of the year
    // 2026-11-22b: rule-based allocation (employed first)
    private final boolean employedFirst = "employed_first".equals(de.tum.bgu.msm.models.resloc.ReslocProperties.get("drivers.license.allocation", "none"));
    private final Map<String, double[]> cellEmp = new HashMap<>();   // area|age -> {employed, n} at the start of the year
    // 2026-11-26: licence holding allocated every year by score (needs the propensity file)
    private final boolean scoreAllocation = "score".equals(de.tum.bgu.msm.models.resloc.ReslocProperties.get("drivers.license.allocation", "none"));
    // 2026-11-26c: drivers.license.inmigrants=keep -> an in-migrant keeps the licence of the person it was copied from (see checkLicenseCreation)
    private final boolean inmigrantsKeep = "keep".equals(de.tum.bgu.msm.models.resloc.ReslocProperties.get("drivers.license.inmigrants", "draw"));

    public DriversLicenseModelMd(DataContainer dataContainer, Properties properties, String targetsFile, Random rnd) {
        super(dataContainer, properties, rnd);
        this.file = targetsFile;
        read();
        if (propensityFile != null) readPropensity();
        if (scoreAllocation && propensityFile == null) throw new RuntimeException("drivers.license.allocation=score needs drivers.license.propensity.file");
    }

    private void readPropensity() {
        final Map<String, Double> b = new HashMap<>();
        try (BufferedReader r = new BufferedReader(new FileReader(propensityFile))) {
            List<String> h = Arrays.asList(r.readLine().trim().split(","));
            int iv = h.indexOf("variable"), ix = h.indexOf("value");
            if (iv < 0 || ix < 0) throw new RuntimeException(propensityFile + ": needs columns variable,value");
            String l;
            while ((l = r.readLine()) != null) {
                if (l.trim().isEmpty()) continue;
                String[] c = l.split(",");
                b.put(c[iv].trim(), Double.parseDouble(c[ix].trim()));
            }
        } catch (IOException e) {
            throw new RuntimeException("Could not read licence propensity " + propensityFile, e);
        }
        bEmployed = b.getOrDefault("employed", 0.); bStudent = b.getOrDefault("student", 0.);
        bFemale = b.getOrDefault("female", 0.); bLnInc = b.getOrDefault("ln_inc", 0.);
        bCars0 = b.getOrDefault("cars0", 0.); bCars1 = b.getOrDefault("cars1", 0.); bCars3 = b.getOrDefault("cars3", 0.);   // 2026-11-26, 0 when absent
    }

    /** b.x of the propensity (2026-11-22a) */
    private double xb(Person pp) {
        double v = 0;
        if (pp.getOccupation() == de.tum.bgu.msm.data.person.Occupation.EMPLOYED) v += bEmployed;
        if (pp.getOccupation() == de.tum.bgu.msm.data.person.Occupation.STUDENT) v += bStudent;
        if (pp.getGender() == de.tum.bgu.msm.data.person.Gender.FEMALE) v += bFemale;
        final Household hh = pp.getHousehold();
        final double inc = hh == null ? 0 : de.tum.bgu.msm.data.household.HouseholdUtil.getAnnualHhIncome(hh);
        final int cars = hh == null ? 2 : hh.getAutos();
        v += cars <= 0 ? bCars0 : cars == 1 ? bCars1 : cars >= 3 ? bCars3 : 0;
        return v + bLnInc * Math.log(Math.max(inc, 5000) / 50000.);
    }

    /** 2026-11-26: logistic term fixed for a person (SplitMix64 of the id -> uniform (0, 1) -> logit) */
    private static double personTerm(int id) {
        long z = id * 0x9E3779B97F4A7C15L + 0x632BE59BD9B4E019L;
        z = (z ^ (z >>> 30)) * 0xBF58476D1CE4E5B9L; z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL; z ^= z >>> 31;
        final double u = ((z >>> 11) + 0.5) / 9007199254740992.0;
        return Math.log(u / (1 - u));
    }

    /** 2026-11-26: the yearly step of drivers.license.allocation=score (see the class comment) */
    private void endYearScore(int year) {
        final Map<String, List<Person>> cells = new HashMap<>();
        for (Person pp : dataContainer.getHouseholdDataManager().getPersons()) {
            if (pp.getAge() < firstAge) continue;
            final String a = area(pp);
            if (a == null) continue;
            cells.computeIfAbsent(a + "|" + Math.min(pp.getAge(), MAX_AGE), k -> new ArrayList<>()).add(pp);
        }
        int persons = 0, holders = 0, gained = 0, lost = 0;
        final long[][] byCars = new long[4][2];   // Maryland persons firstAge+: {persons, holders} by household cars 0, 1, 2, 3+
        for (Map.Entry<String, List<Person>> e : cells.entrySet()) {
            final List<Person> list = e.getValue();
            final int bar = e.getKey().indexOf('|');
            final String ar = e.getKey().substring(0, bar);
            final double pr = target(Integer.parseInt(e.getKey().substring(bar + 1)), ar);
            final int k = (int) Math.floor(pr * list.size() + 0.5);
            final double[] sc = new double[list.size()];
            final Integer[] ord = new Integer[sc.length];
            for (int i = 0; i < sc.length; i++) { sc[i] = xb(list.get(i)) + personTerm(list.get(i).getId()); ord[i] = i; }
            Arrays.sort(ord, (x, y) -> sc[x] != sc[y] ? Double.compare(sc[y], sc[x]) : Integer.compare(list.get(x).getId(), list.get(y).getId()));
            for (int r = 0; r < ord.length; r++) {
                final Person pp = list.get(ord[r]);
                final boolean lic = r < k;
                if (lic && !pp.hasDriverLicense()) gained++; else if (!lic && pp.hasDriverLicense()) lost++;
                pp.setDriverLicense(lic);
                if (lic) holders++;
                if (!AREA_OUTSIDE.equals(ar)) {
                    final Household hh = pp.getHousehold();
                    final int c = Math.max(0, Math.min(3, hh == null ? 0 : hh.getAutos()));
                    byCars[c][0]++; if (lic) byCars[c][1]++;
                }
            }
            persons += list.size();
        }
        final StringBuilder s = new StringBuilder();
        for (int c = 0; c < 4; c++) s.append(String.format(Locale.US, " %d%s: %.3f", c, c == 3 ? "+" : "", byCars[c][0] == 0 ? 0. : (double) byCars[c][1] / byCars[c][0]));
        logger.info("licence model (maryland age profile, allocation by score), year " + year + ": " + holders + " licence holders among " + persons
                + " persons " + firstAge + "+ (" + gained + " gained, " + lost + " lost); Maryland licence rate by household cars" + s
                + "; in-migrants drawn: " + inmigrantsThisYear.size());
        inmigrantsThisYear.clear();
    }

    private static double logistic(double x) { return 1 / (1 + Math.exp(-x)); }

    /** alpha with sum logistic(alpha + xb_i) = target (bisection; 0 < target < n) */
    private static double solveAlpha(double[] xb, double target) {
        double lo = -40, hi = 40;
        for (int it = 0; it < 100; it++) {
            final double mid = 0.5 * (lo + hi);
            double s = 0;
            for (double x : xb) s += logistic(mid + x);
            if (s < target) lo = mid; else hi = mid;
            if (hi - lo < 1e-9) break;
        }
        return 0.5 * (lo + hi);
    }

    private void read() {
        Map<String, List<double[]>> bands = new LinkedHashMap<>();   // area -> {age_from, age_to, target}
        try (BufferedReader r = new BufferedReader(new FileReader(file))) {
            List<String> h = Arrays.asList(r.readLine().trim().split(","));
            int ia = h.indexOf("area"), i0 = h.indexOf("age_from"), i1 = h.indexOf("age_to"), it = h.indexOf("target");
            if (ia < 0 || i0 < 0 || i1 < 0 || it < 0) throw new RuntimeException(file + ": needs columns area,age_from,age_to,target");
            String l;
            while ((l = r.readLine()) != null) {
                if (l.trim().isEmpty()) continue;
                String[] c = l.split(",");
                bands.computeIfAbsent(c[ia].trim(), k -> new ArrayList<>()).add(new double[]{Double.parseDouble(c[i0]), Double.parseDouble(c[i1]), Double.parseDouble(c[it])});
            }
        } catch (IOException e) {
            throw new RuntimeException("Could not read licence targets " + file, e);
        }
        for (Map.Entry<String, List<double[]>> e : bands.entrySet()) {
            List<double[]> b = e.getValue();
            b.sort(Comparator.comparingDouble(x -> x[0]));
            int n = b.size();
            double[] mid = new double[n], val = new double[n];
            for (int i = 0; i < n; i++) {
                double[] x = b.get(i);
                mid[i] = (i == n - 1 && x[1] >= 99) ? x[0] + 5 : (x[0] + x[1]) / 2.0;
                val[i] = x[2];
            }
            int a0 = (int) b.get(0)[0];
            firstAge = Math.min(firstAge, a0);
            double[] p = new double[MAX_AGE + 1];
            for (int a = 0; a <= MAX_AGE; a++) {
                if (a < a0) { p[a] = 0; continue; }
                double v;
                if (n == 1 || a >= mid[n - 1]) v = val[n - 1];
                else {
                    int k = 0;
                    while (k < n - 2 && a > mid[k + 1]) k++;   // segment [mid[k], mid[k+1]]; below mid[0] the first segment is extended
                    v = val[k] + (val[k + 1] - val[k]) * (a - mid[k]) / (mid[k + 1] - mid[k]);
                }
                p[a] = Math.max(0, Math.min(1, v));
            }
            profile.put(e.getKey(), p);
        }
        for (String a : new String[]{AREA_CITY, AREA_STUDY, AREA_REST}) {
            if (!profile.containsKey(a)) throw new RuntimeException(file + ": area " + a + " missing");
        }
        if (!profile.containsKey(AREA_OUTSIDE)) profile.put(AREA_OUTSIDE, profile.get(AREA_REST));
    }

    /** target licence rate P(age, area) */
    public double target(int age, String area) {
        return profile.get(area)[Math.max(0, Math.min(MAX_AGE, age))];
    }

    /** cohort hazard h(a) = max(0, (P(a) - P(a-1)) / (1 - P(a-1))) */
    public double hazard(int age, String area) {
        if (age < firstAge) return 0;
        double p = target(age, area), q = age <= 0 ? 0 : target(age - 1, area);
        return q >= 1 ? 0 : Math.max(0, (p - q) / (1 - q));
    }

    private String area(Person pp) {
        Household hh = pp.getHousehold();
        if (hh == null || hh.getDwellingId() <= 0) return null;
        Dwelling dd = dataContainer.getRealEstateDataManager().getDwelling(hh.getDwellingId());
        if (dd == null) return null;
        Zone z = dataContainer.getGeoData().getZones().get(dd.getZoneId());
        if (!(z instanceof MstmZone) || ((MstmZone) z).getCounty() == null) return null;
        int c = ((MstmZone) z).getCounty().getId();
        if (c == 24510) return AREA_CITY;
        if (STUDY.contains(c)) return AREA_STUDY;
        return c / 1000 == 24 ? AREA_REST : AREA_OUTSIDE;
    }

    @Override
    public void setup() {
        StringBuilder s = new StringBuilder();
        for (String a : new String[]{AREA_CITY, AREA_STUDY, AREA_REST, AREA_OUTSIDE}) {
            s.append(String.format(Locale.US, " %s P(16)=%.3f P(17)=%.3f P(18)=%.3f h(17)=%.3f h(18)=%.3f;", a, target(16, a), target(17, a), target(18, a), hazard(17, a), hazard(18, a)));
        }
        logger.info("licence model: maryland age profile on (drivers.license.targets.file = " + file + ");" + s);
        if (scoreAllocation) logger.info(String.format(Locale.US, "licence model: licence holding allocated every year by score (drivers.license.allocation = score, %s:"
                + " employed %.3f, student %.3f, female %.3f, ln_inc %.3f, cars0 %.3f, cars1 %.3f, cars3 %.3f)", propensityFile, bEmployed, bStudent, bFemale, bLnInc, bCars0, bCars1, bCars3));
        else if (employedFirst) logger.info("licence model: new licences allocated within the cells to employed persons first (drivers.license.allocation = employed_first)");
        if (inmigrantsKeep) logger.info("licence model: in-migrants keep the licence of the resident they are copied from (drivers.license.inmigrants = keep)");
        else if (propensityFile != null) logger.info(String.format(Locale.US, "licence model: new licences allocated within the cells by the propensity of %s"
                + " (employed %.3f, student %.3f, female %.3f, ln_inc %.3f)", propensityFile, bEmployed, bStudent, bFemale, bLnInc));
    }

    @Override
    public void prepareYear(int year) {
        inmigrantsThisYear.clear();
        if (employedFirst && !scoreAllocation) {   // 2026-11-22b: employed share by cell, for the in-migrant draw
            cellEmp.clear();
            for (Person pp : dataContainer.getHouseholdDataManager().getPersons()) {
                if (pp.getAge() < firstAge) continue;
                final String a = area(pp);
                if (a == null) continue;
                final double[] c = cellEmp.computeIfAbsent(a + "|" + Math.min(pp.getAge(), MAX_AGE), k -> new double[2]);
                if (pp.getOccupation() == de.tum.bgu.msm.data.person.Occupation.EMPLOYED) c[0]++;
                c[1]++;
            }
        } else if (propensityFile != null) {   // 2026-11-22a: mean b.x by cell, for the in-migrant draw
            cellXb.clear();
            for (Person pp : dataContainer.getHouseholdDataManager().getPersons()) {
                if (pp.getAge() < firstAge) continue;
                final String a = area(pp);
                if (a == null) continue;
                final double[] c = cellXb.computeIfAbsent(a + "|" + Math.min(pp.getAge(), MAX_AGE), k -> new double[2]);
                c[0] += xb(pp); c[1]++;
            }
        }
    }

    @Override
    public Collection<LicenseEvent> getEventsForCurrentYear(int year) {
        return Collections.emptyList();
    }

    @Override
    public boolean handleEvent(LicenseEvent event) {
        return false;
    }

    @Override
    public void endYear(int year) {
        if (scoreAllocation) { endYearScore(year); return; }
        if (employedFirst) { endYearEmployedFirst(year); return; }
        if (propensityFile != null) { endYearPropensity(year); return; }
        int candidates = 0, licensed = 0;
        for (Person pp : dataContainer.getHouseholdDataManager().getPersons()) {
            if (pp.hasDriverLicense() || pp.getAge() < firstAge || inmigrantsThisYear.contains(pp.getId())) continue;
            String a = area(pp);
            if (a == null) continue;
            candidates++;
            double h = hazard(pp.getAge(), a);
            if (h > 0 && random.nextDouble() < h) {
                licensed++;
                createLicense(pp);
            }
        }
        logger.info("licence model (maryland age profile), year " + year + ": " + licensed + " new licences among " + candidates
                + " unlicensed persons " + firstAge + "+; in-migrants drawn at P: " + inmigrantsThisYear.size());
        inmigrantsThisYear.clear();
    }

    /** 2026-11-22a: the yearly step with the within-cell propensity (same expected number of new licences per cell as endYear) */
    private void endYearPropensity(int year) {
        final Map<String, List<Person>> cells = new HashMap<>();
        for (Person pp : dataContainer.getHouseholdDataManager().getPersons()) {
            if (pp.hasDriverLicense() || pp.getAge() < firstAge || inmigrantsThisYear.contains(pp.getId())) continue;
            final String a = area(pp);
            if (a == null) continue;
            cells.computeIfAbsent(a + "|" + Math.min(pp.getAge(), MAX_AGE), k -> new ArrayList<>()).add(pp);
        }
        int candidates = 0, licensed = 0, employedLicensed = 0;
        final List<String> keys = new ArrayList<>(cells.keySet());
        Collections.sort(keys);   // fixed order, so that the draws are reproducible for a seed
        for (String key : keys) {
            final List<Person> list = cells.get(key);
            candidates += list.size();
            final int bar = key.indexOf('|');
            final double h = hazard(Integer.parseInt(key.substring(bar + 1)), key.substring(0, bar));
            if (h <= 0) continue;
            final double[] xb = new double[list.size()];
            for (int i = 0; i < xb.length; i++) xb[i] = xb(list.get(i));
            final double alpha = h >= 1 ? 40 : solveAlpha(xb, h * xb.length);
            for (int i = 0; i < xb.length; i++) {
                if (random.nextDouble() < logistic(alpha + xb[i])) {
                    licensed++;
                    if (list.get(i).getOccupation() == de.tum.bgu.msm.data.person.Occupation.EMPLOYED) employedLicensed++;
                    createLicense(list.get(i));
                }
            }
        }
        logger.info("licence model (maryland age profile, within-cell propensity), year " + year + ": " + licensed + " new licences ("
                + employedLicensed + " to employed persons) among " + candidates + " unlicensed persons " + firstAge + "+; in-migrants drawn: " + inmigrantsThisYear.size());
        inmigrantsThisYear.clear();
    }

    /** 2026-11-22b: the yearly step with the employed-first rule (same expected number of new licences per cell as endYear) */
    private void endYearEmployedFirst(int year) {
        final Map<String, List<Person>> cells = new HashMap<>();
        for (Person pp : dataContainer.getHouseholdDataManager().getPersons()) {
            if (pp.hasDriverLicense() || pp.getAge() < firstAge || inmigrantsThisYear.contains(pp.getId())) continue;
            final String a = area(pp);
            if (a == null) continue;
            cells.computeIfAbsent(a + "|" + Math.min(pp.getAge(), MAX_AGE), k -> new ArrayList<>()).add(pp);
        }
        int candidates = 0, licensed = 0, employedLicensed = 0;
        final List<String> keys = new ArrayList<>(cells.keySet());
        Collections.sort(keys);
        for (String key : keys) {
            final List<Person> list = cells.get(key);
            list.sort(Comparator.comparingInt(Person::getId));   // reproducible order before the shuffles
            candidates += list.size();
            final int bar = key.indexOf('|');
            final double h = hazard(Integer.parseInt(key.substring(bar + 1)), key.substring(0, bar));
            if (h <= 0) continue;
            final double expected = Math.min(1, h) * list.size();
            int k = (int) Math.floor(expected);
            if (random.nextDouble() < expected - k) k++;
            final List<Person> emp = new ArrayList<>(), other = new ArrayList<>();
            for (Person pp : list) (pp.getOccupation() == de.tum.bgu.msm.data.person.Occupation.EMPLOYED ? emp : other).add(pp);
            Collections.shuffle(emp, random); Collections.shuffle(other, random);
            for (Person pp : emp) { if (k == 0) break; createLicense(pp); k--; licensed++; employedLicensed++; }
            for (Person pp : other) { if (k == 0) break; createLicense(pp); k--; licensed++; }
        }
        logger.info("licence model (maryland age profile, employed first), year " + year + ": " + licensed + " new licences ("
                + employedLicensed + " to employed persons) among " + candidates + " unlicensed persons " + firstAge + "+; in-migrants drawn: " + inmigrantsThisYear.size());
        inmigrantsThisYear.clear();
    }

    @Override
    public void endSimulation() {
    }

    @Override
    public void checkLicenseCreation(int perId) {
        Person pp = dataContainer.getHouseholdDataManager().getPersonFromId(perId);
        if (pp == null) return;
        inmigrantsThisYear.add(perId);
        if (inmigrantsKeep) {   // 2026-11-26c: licence of the copied resident kept, so that licences stay consistent within the household
            if (pp.getAge() < firstAge && pp.hasDriverLicense()) pp.setDriverLicense(false);
            return;
        }
        String a = area(pp);
        if (a == null) return;
        double pr = target(pp.getAge(), a);
        if (employedFirst && !scoreAllocation && pp.getAge() >= firstAge && pr > 0 && pr < 1) {   // 2026-11-22b: employed-first rule in expectation
            final double[] c = cellEmp.get(a + "|" + Math.min(pp.getAge(), MAX_AGE));
            final double e = c == null || c[1] == 0 ? 0 : c[0] / c[1];
            if (e > 0) pr = pp.getOccupation() == de.tum.bgu.msm.data.person.Occupation.EMPLOYED ? Math.min(1, pr / e) : (e >= 1 ? pr : Math.max(0, (pr - e) / (1 - e)));
        } else
        if (propensityFile != null && pp.getAge() >= firstAge && pr > 0 && pr < 1) {   // 2026-11-22a: propensity shift around the cell mean
            final double[] c = cellXb.get(a + "|" + Math.min(pp.getAge(), MAX_AGE));
            final double shift = c == null || c[1] == 0 ? 0 : xb(pp) - c[0] / c[1];
            pr = logistic(Math.log(pr / (1 - pr)) + shift);
        }
        boolean lic = pp.getAge() >= firstAge && random.nextDouble() < pr;
        pp.setDriverLicense(lic);   // a new person in the model: the licence of the person it was copied from is replaced by the draw
        if (pp.getId() == SiloUtil.trackPp && lic) {
            SiloUtil.trackWriter.println("Person " + pp.getId() + " obtained a drivers license (in-migrant).");
        }
    }

    private void createLicense(Person person) {
        person.setDriverLicense(true);
        if (person.getId() == SiloUtil.trackPp) {
            SiloUtil.trackWriter.println("Person " + person.getId() + " obtained a drivers license.");
        }
    }
}
