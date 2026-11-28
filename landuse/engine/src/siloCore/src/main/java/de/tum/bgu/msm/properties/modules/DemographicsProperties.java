package de.tum.bgu.msm.properties.modules;

import de.tum.bgu.msm.properties.PropertiesUtil;

import java.util.ResourceBundle;

public class DemographicsProperties {


    //Marriage
    public final float marriedScaler;
    public final float singleScaler;
    public final float localScaler;
    public final int minMarryAge;
    public final float localMarriageAdjuster;
    public final float localDivorceAdjuster;
    public final float laborParticipationAdjuster;
    public final String laborParticipationFile;
    /** Baltimore 2026 (2026-10-28): employment rates by year (columns year, age, male, female); the rates of the simulated year (the
     * latest year not after it) replace those of demographics.labor.participation.file each year; blank = that single file */
    public final String laborParticipationFileByYear;
    /** Baltimore 2026 (2026-10-28): employment rates by home state and year (columns state, year, age, male, female); the targets and
     * the end-of-year alignment are computed per state x age x sex; persons of other or unknown states use the pooled rates; blank = off */
    public final String laborParticipationFileByState;
    /** Baltimore 2026: per age band x sex multipliers on the employment rates (sex,age_from,age_to,adjuster), calibrated on the statewide ACS employed share by age and sex */
    public final String laborParticipationAdjustersFile;
    public final float localLeaveParentsAdjuster;
    /** Baltimore 2026: share of persons 18-34 leaving the parental home who join an existing non-family household (roommates) */
    public final float leaveParentsJoinShare;
    /** Baltimore 2026 (2026-11-26d): youngest age at which a child leaves the parental home (0 = no limit, as before) */
    public final int leaveParentsMinAge;
    /** Baltimore 2026 (2026-11-26d): share living alone among young singles by age band, employment and licence (file; "" = off) */
    public final String leaveParentsAloneFile;
    public final float onePersonHhMarriageBias;
    public final double marryAbsAgeDiff;
    public final double marryAgeSpreadFac;
    public final float interracialMarriageShare;
    public final String educationTransitionsFile;
    public final double retirementIncomeReplacement;
    public final String regionalScalersFile;
    /** Baltimore 2026 (2026-10-28): partner choice weight exp(-decay x car peak time between the two homes, min); an ASSUMPTION, not
     * estimated: ln 2 / 15 = 0.0462 puts half of the weight within 15 minutes; 0 = no geography (SILO's original partner choice) */
    public final double marriagePartnerDistanceDecay;
    /** Baltimore 2026 (2026-10-28): end-of-year employment alignment pass (EmploymentModelImpl.alignEndOfYear); false = off */
    public final boolean employmentAlignmentEndOfYear;

    public DemographicsProperties(ResourceBundle bundle) {
        PropertiesUtil.newPropertySubmodule("Demographic properties");
        marriedScaler = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.birth.scaler.married", 1.59);
        singleScaler = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.birth.scaler.single", 0.34);
        localScaler = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.local.birth.rate.adjuster", 1.0);
        minMarryAge = PropertiesUtil.getIntProperty(bundle, "demographics.min.age.for.legal.marriage", 18);
        localMarriageAdjuster = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.local.marriage.rate.adjuster", 1.1);
        localDivorceAdjuster = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.local.divorce.rate.adjuster", 1.0);
        laborParticipationAdjuster = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.labor.participation.adjuster", 1.0);
        laborParticipationFile = PropertiesUtil.getStringProperty(bundle, "demographics.labor.participation.file", "");
        laborParticipationFileByYear = PropertiesUtil.getStringProperty(bundle, "demographics.labor.participation.file.byyear", "");
        laborParticipationFileByState = PropertiesUtil.getStringProperty(bundle, "demographics.labor.participation.file.bystate", "");
        laborParticipationAdjustersFile = PropertiesUtil.getStringProperty(bundle, "demographics.labor.participation.adjusters.file", "");
        localLeaveParentsAdjuster = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.local.leave.parents.adjuster", 1.0);
        leaveParentsJoinShare = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.leave.parents.join.share", 0.0);
        leaveParentsMinAge = PropertiesUtil.getIntProperty(bundle, "demographics.leave.parents.min.age", 0);
        leaveParentsAloneFile = PropertiesUtil.getStringProperty(bundle, "demographics.leave.parents.alone.file", "");
        onePersonHhMarriageBias = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.single.pers.hh.marriage.bias", 2);
        marryAbsAgeDiff = PropertiesUtil.getDoubleProperty(bundle, "demographics.age.diff.of.partners.absolute", 2.3);
        marryAgeSpreadFac = PropertiesUtil.getDoubleProperty(bundle, "demographics.age.diff.of.partners.spreadfc", 0.5);
        interracialMarriageShare = (float) PropertiesUtil.getDoubleProperty(bundle, "demographics.interracial.marriage.share", 0.02);
        marriagePartnerDistanceDecay = PropertiesUtil.getDoubleProperty(bundle, "marriage.partner.distance.decay", 0.0);
        employmentAlignmentEndOfYear = PropertiesUtil.getBooleanProperty(bundle, "employment.alignment.endofyear", false);
        // Baltimore 2026: data-driven transitions and regional scalers
        educationTransitionsFile = PropertiesUtil.getStringProperty(bundle, "demographics.education.transitions.file", "input/education_transitions.csv");
        retirementIncomeReplacement = PropertiesUtil.getDoubleProperty(bundle, "demographics.retirement.income.replacement", 0.8);
        regionalScalersFile = PropertiesUtil.getStringProperty(bundle, "demographics.regional.scalers.file", "");

    }
}
