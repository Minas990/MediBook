package com.medibook.model;

import java.util.List;

public class PatientAppointmentsResponse extends Patient {

    private List<Appointment> appointments;

    public List<Appointment> getAppointments() { return appointments; }
}
