package de.tum.bgu.msm.io;

import de.tum.bgu.msm.data.school.SchoolDataMd;
import de.tum.bgu.msm.schools.School;
import de.tum.bgu.msm.schools.SchoolData;
import de.tum.bgu.msm.schools.SchoolFactory;
import de.tum.bgu.msm.schools.SchoolReader;
import de.tum.bgu.msm.schools.SchoolUtils;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.locationtech.jts.geom.Coordinate;

import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;

/**
 * Reads the Maryland school file (Baltimore 2026, stage 2b; built by SILO/schools/build_schools.py).
 * Columns used: id, zone, type, capacity, occupancy, coordX, coordY, startTime, duration (header names
 * case-insensitive; further columns are ignored). Unlike SchoolReaderImpl of the schools extension, the capacity
 * column fills the capacity field and the occupancy column the occupancy field (occupancy = students assigned,
 * counted up), the start time and duration (seconds) are kept so that the final school file carries them, and the
 * optional band column (elementary, middle, high, postsec) is passed to SchoolDataMd for the band-wise search.
 */
public class SchoolReaderMd implements SchoolReader {

    private static final Logger logger = LogManager.getLogger(SchoolReaderMd.class);
    private final SchoolData schoolData;

    public SchoolReaderMd(SchoolData schoolData) {
        this.schoolData = schoolData;
    }

    private static int position(String[] header, String name) {
        for (int i = 0; i < header.length; i++) {
            if (header[i].trim().equalsIgnoreCase(name)) return i;
        }
        return -1;
    }

    private static int required(String[] header, String name, String file) {
        int pos = position(header, name);
        if (pos < 0) {
            throw new RuntimeException("Column " + name + " missing in the school file " + file);
        }
        return pos;
    }

    @Override
    public void readData(String fileName) {
        logger.info("Reading school data from " + fileName);
        SchoolFactory factory = SchoolUtils.getFactory();
        String recString = "";
        int recCount = 0;
        try (BufferedReader in = new BufferedReader(new FileReader(fileName))) {
            recString = in.readLine();
            String[] header = recString.split(",");
            int posId = required(header, "id", fileName);
            int posZone = required(header, "zone", fileName);
            int posType = required(header, "type", fileName);
            int posCapacity = required(header, "capacity", fileName);
            int posOccupancy = required(header, "occupancy", fileName);
            int posCoordX = required(header, "coordX", fileName);
            int posCoordY = required(header, "coordY", fileName);
            int posStart = position(header, "startTime");
            int posDuration = position(header, "duration");
            int posBand = position(header, "band");
            if (posBand < 0) {
                logger.warn("School file " + fileName + " has no band column; middle and high schools are not told apart in the search");
            }

            while ((recString = in.readLine()) != null) {
                if (recString.isBlank()) continue;
                recCount++;
                String[] f = recString.split(",", -1);
                int id = Integer.parseInt(f[posId].trim());
                int zoneId = Integer.parseInt(f[posZone].trim());
                int type = Integer.parseInt(f[posType].trim());
                int capacity = (int) Math.round(Double.parseDouble(f[posCapacity].trim()));
                int occupancy = (int) Math.round(Double.parseDouble(f[posOccupancy].trim()));
                Coordinate coordinate = new Coordinate(Double.parseDouble(f[posCoordX].trim()), Double.parseDouble(f[posCoordY].trim()));
                School school = factory.createSchool(id, type, capacity, occupancy, coordinate, zoneId);
                if (posStart >= 0 && posDuration >= 0) {
                    school.setSchoolStudyingTime(Double.parseDouble(f[posStart].trim()), Double.parseDouble(f[posDuration].trim()));
                }
                schoolData.addSchool(school);
                if (posBand >= 0 && schoolData instanceof SchoolDataMd) {
                    ((SchoolDataMd) schoolData).setBand(id, SchoolDataMd.parseBand(f[posBand]));
                }
            }
        } catch (IOException e) {
            logger.fatal("IO Exception caught reading the school file " + fileName + " (recCount = " + recCount + ", recString = <" + recString + ">)");
            throw new RuntimeException(e);
        }
        logger.info("Finished reading " + recCount + " school records.");
    }
}
