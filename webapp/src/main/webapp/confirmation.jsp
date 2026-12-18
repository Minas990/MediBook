<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%-- This page needs data from ConfirmationServlet. If opened directly, go back to the doctor list. --%>
<c:if test="${empty booking}">
  <c:redirect url="/doctors"/>
</c:if>
<c:set var="pageTitle" value="Booking confirmed"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<h1>Booking confirmation</h1>

<c:choose>
  <c:when test="${booking.notification == 'SENT'}">
    <p class="notice ok">Your appointment is confirmed. Confirmation email and SMS have been sent.</p>
  </c:when>
  <c:otherwise>
    <p class="notice warn">
      Your appointment is confirmed, but the confirmation notification could not be sent right now
      (notification status: <c:out value="${booking.notification}"/>).
    </p>
  </c:otherwise>
</c:choose>

<section class="card">
  <h2>Appointment details</h2>
  <dl class="summary-list">
    <div class="summary-row">
      <dt>Appointment number</dt>
      <dd>#<c:out value="${booking.appointmentId}"/></dd>
    </div>
    <div class="summary-row">
      <dt>Status</dt>
      <dd><c:out value="${booking.status}"/></dd>
    </div>
    <div class="summary-row">
      <dt>Doctor</dt>
      <dd><c:out value="${booking.doctor.name}"/></dd>
    </div>
    <div class="summary-row">
      <dt>Room</dt>
      <dd><c:out value="${booking.doctor.room}"/></dd>
    </div>
    <div class="summary-row">
      <dt>Date</dt>
      <dd><c:out value="${booking.slot.slotDate}"/></dd>
    </div>
    <div class="summary-row">
      <dt>Time</dt>
      <dd><c:out value="${booking.slot.startTime}"/></dd>
    </div>
    <div class="summary-row">
      <dt>Notification status</dt>
      <dd><c:out value="${booking.notification}"/></dd>
    </div>
  </dl>
</section>

<section class="card">
  <h2>Invoice summary</h2>
  <dl class="summary-list">
    <div class="summary-row">
      <dt>Insurance covered</dt>
      <dd><fmt:formatNumber value="${booking.invoice.insuranceCovered}" pattern="#,##0.00"/> EGP</dd>
    </div>
    <div class="summary-row">
      <dt>Booking fee</dt>
      <dd><fmt:formatNumber value="${booking.invoice.bookingFee}" pattern="#,##0.00"/> EGP</dd>
    </div>
    <div class="summary-row summary-total">
      <dt>Total to pay</dt>
      <dd><fmt:formatNumber value="${booking.invoice.total}" pattern="#,##0.00"/> EGP</dd>
    </div>
  </dl>
</section>

<div class="actions">
  <a class="btn" href="${ctx}/my-appointments">My appointments</a>
  <a class="btn" href="${ctx}/doctors">Back to doctors</a>
</div>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
