package com.medibook.servlet;

import com.google.gson.reflect.TypeToken;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.client.ServiceUnavailableException;
import com.medibook.config.AppConfig;
import com.medibook.model.Doctor;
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
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;

/** Available slots of one doctor for slots.jsp; calls Doctor GET /api/doctors/{id} and .../slots. */
@WebServlet("/slots")
public class SlotServlet extends HttpServlet {

    private static final Type SLOT_LIST = new TypeToken<List<Slot>>() { }.getType();
    private static final Pattern ISO_DATE = Pattern.compile("\\d{4}-\\d{2}-\\d{2}");
    private static final String BACK = "/doctors";

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String doctorParam = Errors.trimToNull(req.getParameter("doctorId"));
        String date = Errors.trimToNull(req.getParameter("date"));

        int doctorId;
        try {
            doctorId = Integer.parseInt(doctorParam);
            if (doctorId <= 0) {
                throw new NumberFormatException();
            }
        } catch (NumberFormatException e) {
            Errors.show(req, resp, "Please choose a doctor first", BACK);
            return;
        }
        if (date != null && !ISO_DATE.matcher(date).matches()) {
            Errors.show(req, resp, "The date must look like 2026-12-27", BACK);
            return;
        }

        try {
            ApiResponse doctorReply = ApiClient.get(AppConfig.DOCTOR_URL + "/api/doctors/" + doctorId);
            if (!doctorReply.isSuccess()) {
                Errors.fromResponse(req, resp, doctorReply, BACK);
                return;
            }
            Doctor doctor = doctorReply.fromJson(Doctor.class);
            if (doctor == null) {
                Errors.unexpectedReply(req, resp, BACK);
                return;
            }

            String slotsUrl = AppConfig.DOCTOR_URL + "/api/doctors/" + doctorId + "/slots";
            if (date != null) {
                slotsUrl += "?date=" + URLEncoder.encode(date, StandardCharsets.UTF_8);
            }
            ApiResponse slotsReply = ApiClient.get(slotsUrl);
            if (!slotsReply.isSuccess()) {
                Errors.fromResponse(req, resp, slotsReply, BACK);
                return;
            }
            List<Slot> slots = slotsReply.fromJson(SLOT_LIST);
            if (slots == null) {
                Errors.unexpectedReply(req, resp, BACK);
                return;
            }

            // The service already sorts by date and time, so insertion order is correct.
            Map<String, List<Slot>> slotsByDate = new LinkedHashMap<>();
            for (Slot slot : slots) {
                slotsByDate.computeIfAbsent(slot.getSlotDate(), k -> new ArrayList<>()).add(slot);
            }

            req.setAttribute("doctor", doctor);
            req.setAttribute("slotsByDate", slotsByDate);
            req.setAttribute("selectedDate", date);
            req.getRequestDispatcher("/slots.jsp").forward(req, resp);
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, BACK);
        }
    }
}
