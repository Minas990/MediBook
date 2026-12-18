package com.medibook.model;

public class DoctorAppointmentRow {

    private final int appointmentId;
    private final String startTime;
    private final String patientName;
    private final String patientPhone;
    private final String reason;
    private final String status;

    public DoctorAppointmentRow(
            int appointmentId,
            String startTime,
            String patientName,
            String patientPhone,
            String reason,
            String status) {
        this.appointmentId = appointmentId;
        this.startTime = startTime;
        this.patientName = patientName;
        this.patientPhone = patientPhone;
        this.reason = reason;
        this.status = status;
    }

    public int getAppointmentId() { return appointmentId; }
    public String getStartTime() { return startTime; }
    public String getPatientName() { return patientName; }
    public String getPatientPhone() { return patientPhone; }
    public String getReason() { return reason; }
    public String getStatus() { return status; }
}
