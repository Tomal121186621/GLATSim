package de.tum.bgu.msm.data.household;

import de.tum.bgu.msm.data.person.Occupation;
import de.tum.bgu.msm.data.person.Person;
import de.tum.bgu.msm.util.concurrent.RandomizableConcurrentFunction;
import de.tum.bgu.msm.utils.SiloUtil;

/**
 * Annual income evolution of one person (runs at the end of every year for every person).
 *
 * Baltimore 2026 (change 6, study notes 8.D 2026-06-13/15): the upstream rule shifted every person's income towards the
 * average of their gender x age x occupation cell. Applied to ~all workers every year it collapses the income distribution
 * towards the cell means. Replaced by:
 *   EMPLOYED  freeze-and-grow: keep the person's own income, grow it by the real-wage-growth rate, add mild noise (5 % s.d.).
 *             A genuine new entrant (income 0) is anchored to the cell average of the current population (x noise, 50 % s.d.).
 *   RETIREE   flat in real terms (Social Security is cost-of-living indexed), never below the retiree income floor.
 *   UNEMPLOYED flat in real terms (the wage is replaced once at job loss by the unemployment-benefit level, see EmploymentModelImpl.quitJob).
 *   STUDENT / TODDLER unchanged.
 * Parameters: household data properties real.wage.growth.rate (default 0.0) and retiree.income.floor (default 0).
 *
 * Baltimore 2026 (age-earnings progression): freeze-and-grow alone kept every worker at the wage of the year they were
 * hired, so a worker hired at 20 earned the wage of a 20-year-old for the rest of the career. In the 2016-2024 runs the
 * median income of employed persons aged 25-30 fell from $34,000 to $20,000 and of those aged 30-35 from $43,800 to
 * $29,100, the employed median from $43,600 to $34,800, and households below $25k rose from 13 % to 19.5 %. An employed
 * person's income now also follows the base-year age profile of earnings: it is multiplied each year by the ratio of the
 * base-year (2016) mean income of employed persons of the same sex at the new age to that at the previous age (smoothed
 * over five years of age, bounded to 0.90-1.25), so the person keeps their rank among workers of their age and the
 * cross-sectional age-earnings profile of the base year is reproduced; real wage growth applies on top.
 */
public class IncomeAdjustment extends RandomizableConcurrentFunction<Void> {

    private final Person person;
    private final float[][][] currentIncomeDistribution;
    private final float[][][] baseYearIncomeDistribution;   // Baltimore 2026: base-year mean income by sex, age, employed
    private final double wageGrowthFactor;
    private final int retireeIncomeFloor;

    private final HouseholdDataManager householdData;   // Baltimore 2026: base-year income pools

    IncomeAdjustment(Person person, float[][][] currentIncomeDistribution, float[][][] baseYearIncomeDistribution, double realWageGrowthRate, int retireeIncomeFloor, HouseholdDataManager householdData) {
        super(SiloUtil.getRandomObject().nextLong());
        this.householdData = householdData;
        this.person = person;
        this.currentIncomeDistribution = currentIncomeDistribution;
        this.baseYearIncomeDistribution = baseYearIncomeDistribution;
        this.wageGrowthFactor = 1.0 + realWageGrowthRate;
        this.retireeIncomeFloor = retireeIncomeFloor;
    }

    @Override
    public Void call() {
        person.setIncome(selectNewIncome());
        return null;
    }

    private int selectNewIncome() {
        final int current = person.getAnnualIncome();
        final Occupation occ = person.getOccupation();
        if (occ == Occupation.EMPLOYED) {
            if (current <= 0) {
                final double target = cellAverage();
                return (int) Math.max(0, Math.round(target + random.nextGaussian() * 0.5 * target));
            }
            final double grown = current * wageGrowthFactor * ageEarningsRatio();
            return (int) Math.max(0, Math.round(grown + random.nextGaussian() * 0.05 * grown));
        } else if (occ == Occupation.RETIREE) {
            // Baltimore 2026-11-26j: the floor is applied once, at retirement (EducationModelMd), no longer to every retiree every year.
            // Applied yearly it also lifted the base-year retirees: non-employed persons aged 65-74 below $15,000 fell from 33 % (base)
            // to 9 % after four years, against 35-38 % in the ACS (PUMS 2014-18 and 2020-24, Maryland).
            return current;
        } else if (occ == Occupation.UNEMPLOYED) {
            // Baltimore 2026 (end of the unemployment benefit): the benefit set at job loss (half the earnings, at most $22,360) was
            // kept for the rest of the person's life; non-employed persons aged 26-55 had a median income of $5,000-15,000 in
            // the 2020 microdata against $0-2,100 in the ACS (2018-22). The benefit is now paid until the end of the year after
            // the job loss and then replaced by the non-wage income of a base-year non-employed person of the same sex and age
            // (never above the benefit).
            if (person.getBenefitYears() > 0) {
                person.setBenefitYears(person.getBenefitYears() - 1);
                if (person.getBenefitYears() == 0 && householdData != null) {
                    return Math.min(current, Math.max(0, householdData.drawBaseYearNonEmployedIncome(person.getGender(), person.getAge(), random)));
                }
            }
            return current;   // non-wage income of persons without a job is flat in real terms
        }
        return current;
    }

    /** Baltimore 2026: base-year ratio of mean earnings of employed persons of the person's sex at the current age to the previous age */
    private double ageEarningsRatio() {
        if (baseYearIncomeDistribution == null) return 1.0;
        final int g = person.getGender().ordinal();
        final int age = Math.min(99, person.getAge());
        if (age < 1) return 1.0;
        final double now = baseYearIncomeDistribution[g][age][1], before = baseYearIncomeDistribution[g][age - 1][1];
        if (now <= 0 || before <= 0) return 1.0;
        return Math.max(0.90, Math.min(1.25, now / before));
    }

    private double cellAverage() {
        final int gender = person.getGender().ordinal();
        final int age = Math.min(99, person.getAge());
        return currentIncomeDistribution[gender][age][1];
    }
}
