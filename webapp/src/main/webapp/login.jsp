<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Log in"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<section class="auth">
  <h1>Log in</h1>

  <c:if test="${param.registered == '1'}">
    <p class="notice ok">Your account is ready. Log in to book an appointment.</p>
  </c:if>

  <form method="post" action="${ctx}/login" class="form">
    <label for="email">Email</label>
    <input type="email" id="email" name="email" required autocomplete="email" autofocus>

    <label for="password">Password</label>
    <input type="password" id="password" name="password" required autocomplete="current-password">

    <button type="submit" class="btn">Log in</button>
  </form>

  <p class="aside">New patient? <a href="${ctx}/register.jsp">Create an account</a></p>
</section>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
