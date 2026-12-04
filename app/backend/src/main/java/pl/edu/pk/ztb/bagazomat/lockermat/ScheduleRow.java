package pl.edu.pk.ztb.bagazomat.lockermat;

/** @author Anton Gorokh */
public interface ScheduleRow {

	Long getLockermatId();

	String getTimeZone();

	Integer getWeekday();

	String getOpensAt();

	String getClosesAt();
}
