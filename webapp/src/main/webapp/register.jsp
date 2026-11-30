<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Create account"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<section class="auth">
  <h1>Create your account</h1>

  <form method="post" action="${ctx}/register" class="form">
    <label for="name">Full name</label>
    <input type="text" id="name" name="name" required maxlength="100" autocomplete="name" autofocus>

    <label for="email">Email</label>
    <input type="email" id="email" name="email" required maxlength="100" autocomplete="email">

    <label for="phone">Phone</label>
    <input type="tel" id="phone" name="phone" required inputmode="numeric"
           pattern="01[0-9]{9}" maxlength="11" placeholder="01012345678" autocomplete="tel">
    <span class="hint">11 digits, starting with 01</span>

    <label for="password">Password</label>
    <input type="password" id="password" name="password" required minlength="6" autocomplete="new-password">
    <span class="hint">At least 6 characters</span>

    <label for="insurancePlanCode">Insurance plan</label>
    <select id="insurancePlanCode" name="insurancePlanCode">
      <option value="">No insurance</option>
      <option value="BASIC">BASIC - Basic Health</option>
      <option value="GOLD">GOLD - Gold Care</option>
      <option value="STAFF">STAFF - University Staff</option>
    </select>

    <button type="submit" class="btn">Create account</button>
  </form>

  <p class="aside">Already registered? <a href="${ctx}/login.jsp">Log in</a></p>
</section>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
