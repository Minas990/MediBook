package com.medibook.servlet;

import com.google.gson.JsonObject;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.client.ServiceUnavailableException;
import com.medibook.config.AppConfig;
import com.medibook.model.BookingConfirmation;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

/** book.jsp posts here; calls Appointment POST /api/appointments/book and redirects to /confirmation. */
@WebServlet("/book")
public class BookServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + "/doctors");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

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

        String reason = Errors.trimToNull(req.getParameter("reason"));
        if (reason == null) {
            Errors.show(req, resp, "Please enter a reason for your visit", slotsBack);
            return;
        }
        if (reason.length() > 255) {
            Errors.show(req, resp, "Reason must be 255 characters or fewer", slotsBack);
            return;
        }

        JsonObject body = new JsonObject();
        body.addProperty("patient_id", patientId);
        body.addProperty("doctor_id", doctorId);
        body.addProperty("slot_id", slotId);
        body.addProperty("reason", reason);

        try {
            ApiResponse reply = ApiClient.post(AppConfig.APPOINTMENT_URL + "/api/appointments/book", body);
            if (!reply.isSuccess()) {
                Errors.fromResponse(req, resp, reply, slotsBack);
                return;
            }

            BookingConfirmation booking = reply.fromJson(BookingConfirmation.class);
            if (booking == null || booking.getDoctor() == null
                    || booking.getSlot() == null || booking.getInvoice() == null) {
                Errors.unexpectedReply(req, resp, slotsBack);
                return;
            }

            session.setAttribute("lastBooking", booking);
            resp.sendRedirect(req.getContextPath() + "/confirmation");
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, slotsBack);
        }
    }
}
