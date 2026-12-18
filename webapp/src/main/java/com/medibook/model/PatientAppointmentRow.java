package com.medibook.model;

import java.util.List;

public class PatientAppointmentRow {

    private final int appointmentId;
    private final int doctorId;
    private final String doctorName;
    private final String doctorRoom;
    private final int slotId;
    private final String slotDate;
    private final String startTime;
    private final String reason;
    private final String status;
    private final List<Slot> availableSlots;

    public PatientAppointmentRow(
            int appointmentId,
            int doctorId,
            String doctorName,
            String doctorRoom,
            int slotId,
            String slotDate,
            String startTime,
            String reason,
            String status,
            List<Slot> availableSlots) {
        this.appointmentId = appointmentId;
        this.doctorId = doctorId;
        this.doctorName = doctorName;
        this.doctorRoom = doctorRoom;
        this.slotId = slotId;
        this.slotDate = slotDate;
        this.startTime = startTime;
        this.reason = reason;
        this.status = status;
        this.availableSlots = availableSlots;
    }

    public int getAppointmentId() { return appointmentId; }
    public int getDoctorId() { return doctorId; }
    public String getDoctorName() { return doctorName; }
    public String getDoctorRoom() { return doctorRoom; }
    public int getSlotId() { return slotId; }
    public String getSlotDate() { return slotDate; }
    public String getStartTime() { return startTime; }
    public String getReason() { return reason; }
    public String getStatus() { return status; }
    public List<Slot> getAvailableSlots() { return availableSlots; }
}
