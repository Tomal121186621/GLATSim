package de.tum.bgu.msm.data.person;

public class PersonfactoryMstm implements PersonFactory {

    @Override
    public PersonMstm createPerson(int id, int age,
                                   Gender gender, Occupation occupation,
                                   PersonRole role, int workplace,
                                   int income) {
        return new PersonMstm(id, age, gender,
                occupation, role,
                workplace, income);
    }

    @Override
    public Person giveBirth(Person parent, int id, Gender gender) {
        PersonMstm pp = new PersonMstm(id, 0, gender, Occupation.TODDLER, PersonRole.CHILD, 0, 0);
        pp.setRace(((PersonMstm) parent).getRace());
        return pp;
    }

    @Override
    public PersonMstm duplicate(Person originalPerson, int nextPersonId) {
        PersonMstm duplicate = new PersonMstm(nextPersonId, originalPerson.getAge(),
                originalPerson.getGender(), originalPerson.getOccupation(),
                originalPerson.getRole(), originalPerson.getJobId(), originalPerson.getAnnualIncome());
        duplicate.setRace(((PersonMstm) originalPerson).getRace());
        duplicate.setDriverLicense(originalPerson.hasDriverLicense());
        duplicate.setLastWage(originalPerson.getLastWage());
        duplicate.setBenefitYears(originalPerson.getBenefitYears());   // Baltimore 2026: an in-migrant copy of an unemployed person keeps the wage to return to
        // Baltimore 2026: the copy holds no seat in the original's school; a student copy (in-migrant clone) is marked
        // -2 (student without a school record) and gets a school where the household settles (MovesModelMd)
        duplicate.setSchoolType(((PersonMstm) originalPerson).getSchoolType());
        // 2026-11-22a (education.working.students): the copy of a seat holder of any occupation also looks for a seat
        final int sid = ((PersonMstm) originalPerson).getSchoolId();
        final boolean enrolled = originalPerson.getOccupation() == Occupation.STUDENT
                || (de.tum.bgu.msm.data.school.SchoolDataMd.WORKING_STUDENTS && originalPerson.getOccupation() != Occupation.TODDLER && (sid > 0 || sid == -2));
        duplicate.setSchoolId(enrolled ? -2 : -1);
        return duplicate;
    }
}
