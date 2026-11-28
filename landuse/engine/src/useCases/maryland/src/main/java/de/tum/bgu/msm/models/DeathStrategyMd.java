package de.tum.bgu.msm.models;

import de.tum.bgu.msm.data.person.Gender;
import de.tum.bgu.msm.data.person.Person;
import de.tum.bgu.msm.models.demography.death.DeathStrategy;

import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.util.Arrays;
import java.util.List;

/**
 * Baltimore 2026 (2026-11-26h): death probability by single year of age and sex read from a file (demographics.death.table.file:
 * age,male,female; ages above the last row use the last row). Used with the United States life tables 2017 (NCHS, NVSR 68(7);
 * input/death_rates_us2017.csv, input_build/build_death_rates_1126.py) instead of the stock table of DefaultDeathStrategy, which is not
 * a US table: under 65 its rates are about half the US ones (men aged 40: 0.0012 against 0.0025). Property unset = DefaultDeathStrategy.
 */
public class DeathStrategyMd implements DeathStrategy {

    private final double[] male, female;

    public DeathStrategyMd(String file) {
        final double[] m = new double[121], f = new double[121];
        int last = -1;
        try (BufferedReader r = new BufferedReader(new FileReader(file))) {
            final List<String> h = Arrays.asList(r.readLine().trim().split(","));
            final int ia = h.indexOf("age"), im = h.indexOf("male"), ifm = h.indexOf("female");
            if (ia < 0 || im < 0 || ifm < 0) throw new RuntimeException(file + ": needs columns age,male,female");
            String l;
            while ((l = r.readLine()) != null) {
                if (l.trim().isEmpty()) continue;
                final String[] c = l.split(",");
                final int a = Integer.parseInt(c[ia].trim());
                if (a != last + 1 || a > 120) throw new RuntimeException(file + ": ages must run 0, 1, 2, ... (found " + a + " after " + last + ")");
                m[a] = Double.parseDouble(c[im].trim()); f[a] = Double.parseDouble(c[ifm].trim()); last = a;
            }
        } catch (IOException e) {
            throw new RuntimeException("Could not read death rates " + file, e);
        }
        if (last < 0) throw new RuntimeException(file + ": no rows");
        male = Arrays.copyOf(m, last + 1); female = Arrays.copyOf(f, last + 1);
    }

    @Override
    public double calculateDeathProbability(Person person) {
        final int age = person.getAge();
        if (age < 0) throw new RuntimeException("Undefined negative person age!" + age);
        final double[] t = person.getGender() == Gender.MALE ? male : female;
        return t[Math.min(age, t.length - 1)];
    }
}
