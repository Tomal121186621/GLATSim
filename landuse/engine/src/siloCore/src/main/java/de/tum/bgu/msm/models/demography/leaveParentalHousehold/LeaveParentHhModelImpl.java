/*
 * Copyright  2005 PB Consult Inc.
 *
 *  Licensed under the Apache License, Version 2.0 (the "License");
 *  you may not use this file except in compliance with the License.
 *  You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 *  Unless required by applicable law or agreed to in writing, software
 *  distributed under the License is distributed on an "AS IS" BASIS,
 *  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 *  See the License for the specific language governing permissions and
 *  limitations under the License.
 *
 */
package de.tum.bgu.msm.models.demography.leaveParentalHousehold;

import de.tum.bgu.msm.container.DataContainer;
import de.tum.bgu.msm.data.household.Household;
import de.tum.bgu.msm.data.household.HouseholdDataManager;
import de.tum.bgu.msm.data.household.HouseholdFactory;
import de.tum.bgu.msm.data.person.Person;
import de.tum.bgu.msm.data.person.PersonRole;
import de.tum.bgu.msm.events.impls.person.LeaveParentsEvent;
import de.tum.bgu.msm.models.AbstractModel;
import de.tum.bgu.msm.models.autoOwnership.CreateCarOwnershipModel;
import de.tum.bgu.msm.models.relocation.moves.MovesModel;
import de.tum.bgu.msm.models.relocation.moves.MovesModelImpl;
import de.tum.bgu.msm.properties.Properties;
import de.tum.bgu.msm.utils.SiloUtil;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Random;

/**
 * Simulates children that leave the parental household
 * Author: Rolf Moeckel, PB Albuquerque
 * Created on 30 December 2009 in Cologne
 **/
public class LeaveParentHhModelImpl extends AbstractModel implements LeaveParentHhModel {

    private final static Logger logger = LogManager.getLogger(LeaveParentHhModelImpl.class);

    private final CreateCarOwnershipModel createCarOwnershipModel;
    private final HouseholdFactory hhFactory;
    private final MovesModel movesModel;
    private HouseholdDataManager householdDataManager;
    private final LeaveParentalHouseholdStrategy strategy;
    private int lackOfDwellingFailedLeavingChild;
    // Baltimore 2026 (roommate households): host households by region and the counts of the year
    private final java.util.Map<Integer, List<Integer>> hostsByRegion = new java.util.HashMap<>();
    private int joined, formed;
    // Baltimore 2026 (2026-11-26d): who forms an own household - see ownShare()
    private final List<double[]> aloneRows = new ArrayList<>();   // {age_from, age_to, employed, licence, share living alone}
    private double[] aloneScale = new double[0];                  // per age band of the file: (1 - join share) / mean share of the year's children
    private final List<int[]> aloneBands = new ArrayList<>();     // {age_from, age_to}


    public LeaveParentHhModelImpl(DataContainer dataContainer, MovesModel move,
                                  CreateCarOwnershipModel createCarOwnershipModel, HouseholdFactory hhFactory,
                                  Properties properties, LeaveParentalHouseholdStrategy strategy, Random rnd) {
        super(dataContainer, properties, rnd);
        this.movesModel = move;
        this.createCarOwnershipModel = createCarOwnershipModel;
        this.hhFactory = hhFactory;
        this.householdDataManager = dataContainer.getHouseholdDataManager();
        this.strategy = strategy;
    }

    @Override
    public void setup() {
        final String file = properties.demographics.leaveParentsAloneFile;
        if (file != null && !file.isEmpty()) {
            try (java.io.BufferedReader r = new java.io.BufferedReader(new java.io.FileReader(properties.main.baseDirectory + file))) {
                final List<String> h = java.util.Arrays.asList(r.readLine().trim().split(","));
                final int i0 = h.indexOf("age_from"), i1 = h.indexOf("age_to"), ie = h.indexOf("employed"), il = h.indexOf("licence"), ip = h.indexOf("share_alone");
                if (i0 < 0 || i1 < 0 || ie < 0 || il < 0 || ip < 0) throw new RuntimeException(file + ": needs columns age_from,age_to,employed,licence,share_alone");
                String l;
                while ((l = r.readLine()) != null) {
                    if (l.trim().isEmpty()) continue;
                    final String[] c = l.split(",");
                    final double[] row = {Double.parseDouble(c[i0].trim()), Double.parseDouble(c[i1].trim()), Double.parseDouble(c[ie].trim()), Double.parseDouble(c[il].trim()), Double.parseDouble(c[ip].trim())};
                    aloneRows.add(row);
                    boolean known = false;
                    for (int[] b : aloneBands) if (b[0] == (int) row[0] && b[1] == (int) row[1]) known = true;
                    if (!known) aloneBands.add(new int[]{(int) row[0], (int) row[1]});
                }
            } catch (java.io.IOException e) {
                throw new RuntimeException("Could not read " + file, e);
            }
            logger.info("  Leaving the parental home: own household by employment and licence (demographics.leave.parents.alone.file = " + file + ", " + aloneRows.size() + " rows)");
        }
        if (properties.demographics.leaveParentsMinAge > 0) logger.info("  Leaving the parental home: from age " + properties.demographics.leaveParentsMinAge + " (demographics.leave.parents.min.age)");
    }

    private int aloneBand(int age) {
        for (int b = 0; b < aloneBands.size(); b++) if (age >= aloneBands.get(b)[0] && age <= aloneBands.get(b)[1]) return b;
        return -1;
    }

    /** share living alone among singles of the person's age band, employment and licence (file); -1 = age outside the file */
    private double aloneShare(Person p) {
        final int e = p.getOccupation() == de.tum.bgu.msm.data.person.Occupation.EMPLOYED ? 1 : 0, l = p.hasDriverLicense() ? 1 : 0;
        for (double[] row : aloneRows) if (p.getAge() >= row[0] && p.getAge() <= row[1] && (int) row[2] == e && (int) row[3] == l) return row[4];
        return -1;
    }

    /**
     * Baltimore 2026 (2026-11-26d): probability that a leaver forms an own household instead of joining a roommate household.
     * Before, it was 1 - join share for everybody, so that the new one-person households were a random draw of the children at home:
     * of those aged 18-24 formed in 2016-2018, 61 % were employed and 70 % held a licence, against 83 % and 86 % of the one-person
     * households of that age in the base year (and 9,500 persons aged 16-17 lived alone, 177 in the base year). With the licence terms
     * of the car ownership model these households stay without a car (Maryland households without a car 8.7 % -> 10.1 % by 2024).
     * Now the probability is proportional to the share living alone among the singles of the base year with the person's age band,
     * employment and licence (file), scaled each year so that the mean over the children at home of the band stays 1 - join share.
     * The number of leavers and the split between own and roommate households are unchanged; only who takes which changes.
     */
    private double ownShare(Person p) {
        final double join = properties.demographics.leaveParentsJoinShare;
        final int b = aloneRows.isEmpty() ? -1 : aloneBand(p.getAge());
        final double s = b < 0 ? -1 : aloneShare(p);
        if (s < 0 || aloneScale.length <= b || aloneScale[b] <= 0) return 1 - join;
        return Math.min(1, aloneScale[b] * s);
    }

    @Override
    public void prepareYear(int year) {
        lackOfDwellingFailedLeavingChild = 0;
        joined = formed = 0;
        hostsByRegion.clear();
        if (properties.demographics.leaveParentsJoinShare <= 0) return;
        if (!aloneRows.isEmpty()) {   // 2026-11-26d: yearly scale of the own-household shares (see ownShare)
            final double[] sum = new double[aloneBands.size()], n = new double[aloneBands.size()];
            for (Person p : householdDataManager.getPersons()) {
                if (p.getRole() != PersonRole.CHILD || p.getHousehold() == null || p.getHousehold().getHhSize() < 2) continue;
                final int b = aloneBand(p.getAge());
                if (b < 0) continue;
                final double s = aloneShare(p);
                if (s >= 0) { sum[b] += s; n[b]++; }
            }
            aloneScale = new double[aloneBands.size()];
            for (int b = 0; b < aloneScale.length; b++) aloneScale[b] = sum[b] > 0 ? (1 - properties.demographics.leaveParentsJoinShare) * n[b] / sum[b] : 0;
        }
        for (Household hh : householdDataManager.getHouseholds()) {
            if (isHost(hh)) hostsByRegion.computeIfAbsent(regionOf(hh), k -> new ArrayList<>()).add(hh.getId());
        }
    }

    /**
     * Baltimore 2026 (roommate households): a household that a young adult leaving home can join as a roommate - one to three
     * persons, all of them adults aged 18-39 without partner or child role (a non-family household of young adults).
     */
    private boolean isHost(Household hh) {
        if (hh == null || hh.getHhSize() < 1 || hh.getHhSize() > 3 || hh.getDwellingId() <= 0) return false;
        for (Person p : hh.getPersons().values()) {
            if (p.getAge() < 18 || p.getAge() > 39 || p.getRole() != PersonRole.SINGLE) return false;
        }
        return true;
    }

    private int regionOf(Household hh) {
        final de.tum.bgu.msm.data.dwelling.Dwelling dd = dataContainer.getRealEstateDataManager().getDwelling(hh.getDwellingId());
        if (dd == null) return -1;
        return dataContainer.getGeoData().getZones().get(dd.getZoneId()).getRegion().getId();
    }

    /**
     * Baltimore 2026 (roommate households): before, every young adult leaving home formed a one-person household (74 % of them
     * below $25k against 13.5 % of ACS householders aged 25-29). In the ACS PUMS 2014-18 (Maryland, persons 18-34 in non-family
     * households, cohabiting couples excluded) 54.8 % live in a non-family household of two or more persons and 38.6 % are
     * roomers, housemates or other non-relatives of the householder, i.e. joined a household formed by somebody else. A leaver
     * aged 18-34 therefore joins, with probability demographics.leave.parents.join.share (0.386), a host household of the parents'
     * region (isHost; leavers who formed their own household earlier in the year are hosts too, so households of several leavers
     * form); if no host is found among 20 draws, or otherwise, the leaver forms a one-person household as before.
     */
    private boolean joinHost(Person per) {
        if (per.getAge() < 18 || per.getAge() > 34 || random.nextDouble() < ownShare(per)) return false;   // 2026-11-26d: ownShare = 1 - join share when no file is set
        final Household parents = per.getHousehold();
        final List<Integer> hosts = hostsByRegion.get(regionOf(parents));
        if (hosts == null || hosts.isEmpty()) return false;
        for (int k = 0; k < 20; k++) {
            final Household host = householdDataManager.getHouseholdFromId(hosts.get(random.nextInt(hosts.size())));
            if (host == null || host == parents || !isHost(host)) continue;
            householdDataManager.saveHouseholdMemento(parents);
            householdDataManager.saveHouseholdMemento(host);
            householdDataManager.removePersonFromHousehold(per);
            householdDataManager.addPersonToHousehold(per, host);
            per.setRole(PersonRole.SINGLE);
            joined++;
            if (per.getId() == SiloUtil.trackPp || host.getId() == SiloUtil.trackHh) {
                SiloUtil.trackWriter.println("Person " + per.getId() + " left the parental household " + parents.getId() + " and joined household " + host.getId() + ".");
            }
            return true;
        }
        return false;
    }

    @Override
    public Collection<LeaveParentsEvent> getEventsForCurrentYear(int year) {
        final List<LeaveParentsEvent> events = new ArrayList<>();
        for (Person person : dataContainer.getHouseholdDataManager().getPersons()) {
            if (qualifiesForParentalHHLeave(person)) {
                events.add(new LeaveParentsEvent(person.getId()));
            }
        }
        return events;
    }

    @Override
    public boolean handleEvent(LeaveParentsEvent event) {
        final Person per = householdDataManager.getPersonFromId(event.getPersonId());
        if (per != null && qualifiesForParentalHHLeave(per) && per.getAge() >= properties.demographics.leaveParentsMinAge) {   // 2026-11-26d: minimum age
            final double prob = strategy.calculateLeaveParentsProbability(per) * properties.demographics.localLeaveParentsAdjuster;   // Baltimore 2026: calibrated to the share of adults 18-34 living with parents
            if (random.nextDouble() < prob) {
                return leaveHousehold(per);
            }
        }
        return false;
    }

    @Override
    public void endYear(int year) {
        logger.info("  Leaving the parental home " + year + ": " + formed + " new households, " + joined + " joined a roommate household");
        if (lackOfDwellingFailedLeavingChild > 0) {
            logger.warn("  Encountered " + lackOfDwellingFailedLeavingChild + " cases " +
                    "where child wanted to leave parental household but could not find vacant dwelling.");
        }

    }

    @Override
    public void endSimulation() {

    }

    boolean leaveHousehold(Person per) {
        if (properties.demographics.leaveParentsJoinShare > 0 && joinHost(per)) return true;   // Baltimore 2026 (roommate households)
        // search if dwelling is available
        Household fakeHypotheticalHousehold = hhFactory.createHousehold(-1, -1, 0);
        fakeHypotheticalHousehold.addPerson(per);
        final int newDwellingId = movesModel.searchForNewDwelling(fakeHypotheticalHousehold);
        if (newDwellingId < 0) {
            if (per.getId() == SiloUtil.trackPp || per.getHousehold().getId() == SiloUtil.trackHh) {
                SiloUtil.trackWriter.println(
                        "Person " + per.getId() + " wanted to but could not leave parental Household "
                                + per.getHousehold().getId() + " because no appropriate vacant dwelling was found.");
            }
            lackOfDwellingFailedLeavingChild++;
            return false;
        }

        final HouseholdDataManager households = dataContainer.getHouseholdDataManager();
        final Household hhOfThisPerson = households.getHouseholdFromId(per.getHousehold().getId());
        dataContainer.getHouseholdDataManager().saveHouseholdMemento(hhOfThisPerson);
        households.removePersonFromHousehold(per);

        final int newHhId = households.getNextHouseholdId();
        final Household newHousehold = hhFactory.createHousehold(newHhId, -1, 0);
        dataContainer.getHouseholdDataManager().addHousehold(newHousehold);
        households.addPersonToHousehold(per, newHousehold);
        per.setRole(PersonRole.SINGLE);

        movesModel.moveHousehold(newHousehold, -1, newDwellingId);
        formed++;
        if (properties.demographics.leaveParentsJoinShare > 0 && per.getAge() >= 18 && per.getAge() <= 39) {
            hostsByRegion.computeIfAbsent(regionOf(newHousehold), k -> new ArrayList<>()).add(newHousehold.getId());   // later leavers may join
        }
        if (createCarOwnershipModel != null) {
            createCarOwnershipModel.simulateCarOwnership(newHousehold);
        }

        if (per.getId() == SiloUtil.trackPp || hhOfThisPerson.getId() == SiloUtil.trackHh ||
                newHousehold.getId() == SiloUtil.trackHh) {
            SiloUtil.trackWriter.println("Person " + per.getId() +
                    " has left the parental newHousehold " + hhOfThisPerson.getId() +
                    " and established the new newHousehold " + newHhId + ".");
        }
        return true;
    }

    private boolean qualifiesForParentalHHLeave(Person person) {
        return (householdDataManager.getHouseholdFromId(person.getHousehold().getId()).getHhSize() >= 2 && person.getRole() == PersonRole.CHILD);
    }
}
