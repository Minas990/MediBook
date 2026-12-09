package com.medibook.servlet;

import com.medibook.model.BookingConfirmation;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

/** Displays the latest completed booking from session on confirmation.jsp (PRG target). */
@WebServlet("/confirmation")
public class ConfirmationServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        HttpSession session = req.getSession(false);
        Object lastBooking = session == null ? null : session.getAttribute("lastBooking");
        if (!(lastBooking instanceof BookingConfirmation)) {
            resp.sendRedirect(req.getContextPath() + "/doctors");
            return;
        }

        req.setAttribute("booking", lastBooking);
        req.getRequestDispatcher("/confirmation.jsp").forward(req, resp);
    }
}
