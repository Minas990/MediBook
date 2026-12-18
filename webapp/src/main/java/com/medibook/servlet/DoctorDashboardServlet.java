package com.medibook.servlet;

import com.google.gson.reflect.TypeToken;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.client.ServiceUnavailableException;
import com.medibook.config.AppConfig;
import com.medibook.model.Appointment;
import com.medibook.model.Doctor;
import com.medibook.model.DoctorAppointmentRow;
import com.medibook.model.Patient;
import com.medibook.model.Slot;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.lang.reflect.Type;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * F1 Doctor Dashboard: pick a doctor and date, view that day's appointments
 * with patient names, and mark CONFIRMED appointments as COMPLETED.
 */
@WebServlet({"/doctor", "/doctor-dashboard"})
public class DoctorDashboardServlet extends HttpServlet {

    private static final Type DOCTOR_LIST = new TypeToken<List<Doctor>>() { }.getType();
    private static final Type APPOINTMENT_LIST = new TypeToken<List<Appointment>>() { }.getType();
    private static final String DEFAULT_DATE = "2026-12-27";
    private static final String BACK = "/doctor";

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

        String doctorIdRaw = Errors.trimToNull(req.getParameter("doctorId"));
        String dateRaw = Errors.trimToNull(req.getParameter("date"));
        String selectedDate = dateRaw != null ? dateRaw : DEFAULT_DATE;

        Integer selectedDoctorId = null;
        if (doctorIdRaw != null) {
            selectedDoctorId = Errors.parsePositiveInt(doctorIdRaw);
            if (selectedDoctorId == null) {
                Errors.show(req, resp, "Please select a valid doctor", BACK);
                return;
            }
        }

        if (dateRaw != null) {
            try {
                LocalDate.parse(selectedDate);
            } catch (DateTimeParseException e) {
                Errors.show(req, resp, "Date must be in YYYY-MM-DD format", BACK);
                return;
            }
        }

        try {
            ApiResponse doctorsReply = ApiClient.get(AppConfig.DOCTOR_URL + "/api/doctors");
            if (!doctorsReply.isSuccess()) {
                Errors.fromResponse(req, resp, doctorsReply, BACK);
                return;
            }
            List<Doctor> doctors = doctorsReply.fromJson(DOCTOR_LIST);
            if (doctors == null) {
                Errors.unexpectedReply(req, resp, BACK);
                return;
            }

            Doctor selectedDoctor = null;
            if (selectedDoctorId != null) {
                for (Doctor d : doctors) {
                    if (d.getDoctorId() == selectedDoctorId) {
                        selectedDoctor = d;
                        break;
                    }
                }
            } else if (!doctors.isEmpty()) {
                selectedDoctor = doctors.get(0);
                selectedDoctorId = selectedDoctor.getDoctorId();
            }

            List<DoctorAppointmentRow> rows = new ArrayList<>();
            int confirmedCount = 0;
            int completedCount = 0;

            if (selectedDoctorId != null) {
                String apptsUrl = AppConfig.APPOINTMENT_URL + "/api/appointments?doctor_id="
                        + selectedDoctorId
                        + "&date=" + URLEncoder.encode(selectedDate, StandardCharsets.UTF_8);
                ApiResponse apptsReply = ApiClient.get(apptsUrl);
                if (!apptsReply.isSuccess()) {
                    Errors.fromResponse(req, resp, apptsReply, BACK);
                    return;
                }
                List<Appointment> appointments = apptsReply.fromJson(APPOINTMENT_LIST);
                if (appointments == null) {
                    Errors.unexpectedReply(req, resp, BACK);
                    return;
                }

                Map<Integer, Slot> slotCache = new HashMap<>();
                Map<Integer, Patient> patientCache = new HashMap<>();

                for (Appointment appt : appointments) {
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

                    Patient patient = patientCache.get(appt.getPatientId());
                    if (patient == null) {
                        ApiResponse patientReply = ApiClient.get(
                                AppConfig.PATIENT_URL + "/api/patients/" + appt.getPatientId());
                        if (!patientReply.isSuccess()) {
                            Errors.fromResponse(req, resp, patientReply, BACK);
                            return;
                        }
                        patient = patientReply.fromJson(Patient.class);
                        if (patient == null) {
                            Errors.unexpectedReply(req, resp, BACK);
                            return;
                        }
                        patientCache.put(appt.getPatientId(), patient);
                    }

                    if ("CONFIRMED".equals(appt.getStatus())) {
                        confirmedCount++;
                    } else if ("COMPLETED".equals(appt.getStatus())) {
                        completedCount++;
                    }

                    rows.add(new DoctorAppointmentRow(
                            appt.getAppointmentId(),
                            slot.getStartTime(),
                            patient.getName(),
                            patient.getPhone(),
                            appt.getReason(),
                            appt.getStatus()));
                }

                rows.sort(Comparator.comparing(DoctorAppointmentRow::getStartTime));
            }

            req.setAttribute("loaded", Boolean.TRUE);
            req.setAttribute("doctors", doctors);
            req.setAttribute("selectedDoctor", selectedDoctor);
            req.setAttribute("selectedDoctorId", selectedDoctorId);
            req.setAttribute("selectedDate", selectedDate);
            req.setAttribute("appointments", rows);
            req.setAttribute("totalCount", rows.size());
            req.setAttribute("confirmedCount", confirmedCount);
            req.setAttribute("completedCount", completedCount);
            req.setAttribute("completedId", Errors.parsePositiveInt(req.getParameter("completed")));
            req.getRequestDispatcher("/doctor.jsp").forward(req, resp);
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, BACK);
        }
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

        Integer appointmentId = Errors.parsePositiveInt(req.getParameter("appointmentId"));
        Integer doctorId = Errors.parsePositiveInt(req.getParameter("doctorId"));
        String date = Errors.trimToNull(req.getParameter("date"));

        String backUrl = BACK;
        if (doctorId != null && date != null) {
            backUrl = BACK + "?doctorId=" + doctorId + "&date=" + URLEncoder.encode(date, StandardCharsets.UTF_8);
        }

        if (appointmentId == null) {
            Errors.show(req, resp, "Invalid appointment ID", backUrl);
            return;
        }

        try {
            ApiResponse reply = ApiClient.put(
                    AppConfig.APPOINTMENT_URL + "/api/appointments/" + appointmentId + "/complete",
                    null);
            if (!reply.isSuccess()) {
                Errors.fromResponse(req, resp, reply, backUrl);
                return;
            }

            String redirect = req.getContextPath() + BACK + "?completed=" + appointmentId;
            if (doctorId != null) {
                redirect += "&doctorId=" + doctorId;
            }
            if (date != null) {
                redirect += "&date=" + URLEncoder.encode(date, StandardCharsets.UTF_8);
            }
            resp.sendRedirect(redirect);
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, backUrl);
        }
    }
}
