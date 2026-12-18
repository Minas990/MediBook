package com.medibook.model;

import com.google.gson.annotations.SerializedName;

public class Appointment {

    @SerializedName("appointment_id")
    private int appointmentId;
    @SerializedName("patient_id")
    private int patientId;
    @SerializedName("doctor_id")
    private int doctorId;
    @SerializedName("slot_id")
    private int slotId;
    private String reason;
    private String status;
    @SerializedName("created_at")
    private String createdAt;
    @SerializedName("updated_at")
    private String updatedAt;

    public int getAppointmentId() { return appointmentId; }
    public int getPatientId() { return patientId; }
    public int getDoctorId() { return doctorId; }
    public int getSlotId() { return slotId; }
    public String getReason() { return reason; }
    public String getStatus() { return status; }
    public String getCreatedAt() { return createdAt; }
    public String getUpdatedAt() { return updatedAt; }
}
