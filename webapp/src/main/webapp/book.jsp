<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%-- This page needs data from QuoteServlet. If opened directly, go back to the doctor list. --%>
<c:if test="${empty doctor or empty slot or empty quote}">
  <c:redirect url="/doctors"/>
</c:if>
<c:set var="pageTitle" value="Confirm booking"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<p class="crumb"><a href="${ctx}/slots?doctorId=${doctor.doctorId}">&larr; Available slots</a></p>

<h1>Confirm your appointment</h1>

<section class="card">
  <h2>Appointment summary</h2>
  <dl class="summary-list">
    <div class="summary-row">
      <dt>Doctor</dt>
      <dd><c:out value="${doctor.name}"/> (<c:out value="${doctor.specialty}"/>)</dd>
    </div>
    <div class="summary-row">
      <dt>Room</dt>
      <dd><c:out value="${doctor.room}"/></dd>
    </div>
    <div class="summary-row">
      <dt>Date</dt>
      <dd><c:out value="${slot.slotDate}"/></dd>
    </div>
    <div class="summary-row">
      <dt>Time</dt>
      <dd><c:out value="${slot.startTime}"/></dd>
    </div>
  </dl>
</section>

<section class="card">
  <h2>Price breakdown</h2>
  <dl class="summary-list">
    <div class="summary-row">
      <dt>Consultation fee</dt>
      <dd><fmt:formatNumber value="${quote.consultationFee}" pattern="#,##0.00"/> EGP</dd>
    </div>
    <div class="summary-row">
      <dt>Loyalty discount</dt>
      <dd>
        <c:if test="${quote.loyaltyDiscount > 0}">-</c:if><fmt:formatNumber value="${quote.loyaltyDiscount}" pattern="#,##0.00"/> EGP
      </dd>
    </div>
    <div class="summary-row">
      <dt>
        Insurance coverage
        <span class="muted small">(<c:out value="${empty quote.insurancePlan ? 'None' : quote.insurancePlan}"/>)</span>
      </dt>
      <dd>
        <c:if test="${quote.insuranceCovered > 0}">-</c:if><fmt:formatNumber value="${quote.insuranceCovered}" pattern="#,##0.00"/> EGP
      </dd>
    </div>
    <div class="summary-row">
      <dt>Booking fee</dt>
      <dd><fmt:formatNumber value="${quote.bookingFee}" pattern="#,##0.00"/> EGP</dd>
    </div>
    <div class="summary-row summary-total">
      <dt>Total to pay</dt>
      <dd><fmt:formatNumber value="${quote.total}" pattern="#,##0.00"/> EGP</dd>
    </div>
  </dl>
</section>

<form method="post" action="${ctx}/book" class="form card">
  <input type="hidden" name="doctorId" value="${doctor.doctorId}">
  <input type="hidden" name="slotId" value="${slot.slotId}">

  <label for="reason">Reason for visit</label>
  <textarea id="reason" name="reason" rows="3" maxlength="255" required
            placeholder="Briefly describe your symptoms or visit reason" autofocus></textarea>
  <span class="hint">Up to 255 characters</span>

  <div class="actions">
    <button type="submit" class="btn">Confirm booking</button>
    <a href="${ctx}/slots?doctorId=${doctor.doctorId}" class="btn secondary">Choose another slot</a>
  </div>
</form>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
