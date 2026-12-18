package com.medibook.servlet;

import com.google.gson.reflect.TypeToken;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.client.ServiceUnavailableException;
import com.medibook.config.AppConfig;
import com.medibook.model.Appointment;
import com.medibook.model.Doctor;
import com.medibook.model.PatientAppointmentRow;
import com.medibook.model.PatientAppointmentsResponse;
import com.medibook.model.Slot;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import java.lang.reflect.Type;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Lists the logged-in patient's appointments for my-appointments.jsp.
 * Calls Patient GET /api/patients/{patient_id}/appointments and enriches
 * each row with doctor/slot details (plus available slots for F2 reschedule).
 */
@WebServlet("/my-appointments")
public class MyAppointmentsServlet extends HttpServlet {

    private static final Type SLOT_LIST = new TypeToken<List<Slot>>() { }.getType();
    private static final String BACK = "/doctors";

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

        HttpSession session = req.getSession(false);
        Integer patientId = session == null ? null : (Integer) session.getAttribute("patientId");
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }

        try {
            ApiResponse patientApptsReply = ApiClient.get(
                    AppConfig.PATIENT_URL + "/api/patients/" + patientId + "/appointments");
            if (!patientApptsReply.isSuccess()) {
                Errors.fromResponse(req, resp, patientApptsReply, BACK);
                return;
            }
            PatientAppointmentsResponse data = patientApptsReply.fromJson(PatientAppointmentsResponse.class);
            if (data == null || data.getAppointments() == null) {
                Errors.unexpectedReply(req, resp, BACK);
                return;
            }

            Map<Integer, Doctor> doctorCache = new HashMap<>();
            Map<Integer, Slot> slotCache = new HashMap<>();
            Map<Integer, List<Slot>> availableSlotsCache = new HashMap<>();

            List<PatientAppointmentRow> rows = new ArrayList<>();
            for (Appointment appt : data.getAppointments()) {
                Doctor doctor = doctorCache.get(appt.getDoctorId());
                if (doctor == null) {
                    ApiResponse docReply = ApiClient.get(
                            AppConfig.DOCTOR_URL + "/api/doctors/" + appt.getDoctorId());
                    if (!docReply.isSuccess()) {
                        Errors.fromResponse(req, resp, docReply, BACK);
                        return;
                    }
                    doctor = docReply.fromJson(Doctor.class);
                    if (doctor == null) {
                        Errors.unexpectedReply(req, resp, BACK);
                        return;
                    }
                    doctorCache.put(appt.getDoctorId(), doctor);
                }

                Slot slot = slotCache.get(appt.getSlotId());
                if (slot == null) {
                    ApiResponse slotReply = ApiClient.get(
                            AppConfig.DOCTOR_URL + "/api/slots/" + appt.getSlotId());
                    if (!slotReply.isSuccess()) {
                        Errors.fromResponse(req, resp, slotReply, BACK);
                        return;
                    }
                    slot = slotReply.fromJson(Slot.class);
                    if (slot == null) {
                        Errors.unexpectedReply(req, resp, BACK);
                        return;
                    }
                    slotCache.put(appt.getSlotId(), slot);
                }

                List<Slot> availableSlots = Collections.emptyList();
                if ("CONFIRMED".equals(appt.getStatus())) {
                    availableSlots = availableSlotsCache.get(appt.getDoctorId());
                    if (availableSlots == null) {
                        ApiResponse availReply = ApiClient.get(
                                AppConfig.DOCTOR_URL + "/api/doctors/" + appt.getDoctorId() + "/slots");
                        if (!availReply.isSuccess()) {
                            Errors.fromResponse(req, resp, availReply, BACK);
                            return;
                        }
                        availableSlots = availReply.fromJson(SLOT_LIST);
                        if (availableSlots == null) {
                            Errors.unexpectedReply(req, resp, BACK);
                            return;
                        }
                        availableSlotsCache.put(appt.getDoctorId(), availableSlots);
                    }
                }

                rows.add(new PatientAppointmentRow(
                        appt.getAppointmentId(),
                        doctor.getDoctorId(),
                        doctor.getName(),
                        doctor.getRoom(),
                        slot.getSlotId(),
                        slot.getSlotDate(),
                        slot.getStartTime(),
                        appt.getReason(),
                        appt.getStatus(),
                        availableSlots));
            }

            req.setAttribute("loaded", Boolean.TRUE);
            req.setAttribute("patient", data);
            req.setAttribute("appointments", rows);
            req.setAttribute("cancelledId", Errors.parsePositiveInt(req.getParameter("cancelled")));
            req.setAttribute("rescheduledId", Errors.parsePositiveInt(req.getParameter("rescheduled")));
            req.getRequestDispatcher("/my-appointments.jsp").forward(req, resp);
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, BACK);
        }
    }
}
