package com.medibook.servlet;

import com.google.gson.JsonObject;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.client.ServiceUnavailableException;
import com.medibook.config.AppConfig;
import com.medibook.model.Doctor;
import com.medibook.model.Quote;
import com.medibook.model.Slot;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

/** Loads doctor, slot, and billing quote for book.jsp. */
@WebServlet("/quote")
public class QuoteServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        HttpSession session = req.getSession(false);
        Integer patientId = session == null ? null : (Integer) session.getAttribute("patientId");
        if (patientId == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }

        Integer doctorId = Errors.parsePositiveInt(req.getParameter("doctorId"));
        if (doctorId == null) {
            Errors.show(req, resp, "Please choose a doctor first", "/doctors");
            return;
        }

        String slotsBack = "/slots?doctorId=" + doctorId;
        Integer slotId = Errors.parsePositiveInt(req.getParameter("slotId"));
        if (slotId == null) {
            Errors.show(req, resp, "Please choose a time slot first", slotsBack);
            return;
        }

        try {
            ApiResponse doctorReply = ApiClient.get(AppConfig.DOCTOR_URL + "/api/doctors/" + doctorId);
            if (!doctorReply.isSuccess()) {
                Errors.fromResponse(req, resp, doctorReply, "/doctors");
                return;
            }
            Doctor doctor = doctorReply.fromJson(Doctor.class);
            if (doctor == null) {
                Errors.unexpectedReply(req, resp, "/doctors");
                return;
            }

            ApiResponse slotReply = ApiClient.get(AppConfig.DOCTOR_URL + "/api/slots/" + slotId);
            if (!slotReply.isSuccess()) {
                Errors.fromResponse(req, resp, slotReply, slotsBack);
                return;
            }
            Slot slot = slotReply.fromJson(Slot.class);
            if (slot == null) {
                Errors.unexpectedReply(req, resp, slotsBack);
                return;
            }

            if (slot.getDoctorId() != doctorId) {
                Errors.show(req, resp, "That slot does not belong to the selected doctor", slotsBack);
                return;
            }
            if (!"AVAILABLE".equals(slot.getStatus())) {
                Errors.show(req, resp, "This time slot is no longer available. Please choose another slot.", slotsBack);
                return;
            }

            JsonObject quoteBody = new JsonObject();
            quoteBody.addProperty("patient_id", patientId);
            quoteBody.addProperty("doctor_id", doctorId);

            ApiResponse quoteReply = ApiClient.post(AppConfig.BILLING_URL + "/api/billing/quote", quoteBody);
            if (!quoteReply.isSuccess()) {
                Errors.fromResponse(req, resp, quoteReply, slotsBack);
                return;
            }
            Quote quote = quoteReply.fromJson(Quote.class);
            if (quote == null) {
                Errors.unexpectedReply(req, resp, slotsBack);
                return;
            }

            req.setAttribute("doctor", doctor);
            req.setAttribute("slot", slot);
            req.setAttribute("quote", quote);
            req.getRequestDispatcher("/book.jsp").forward(req, resp);
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, slotsBack);
        }
    }
}
