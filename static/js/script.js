/**
 * CloudDeploy Frontend Interactivity
 * - Responsive mobile menu
 * - Scroll-spy navigation & reveal animations
 * - Interactive AWS architecture layer inspector
 * - Live /health & /api/status diagnostics
 * - Validated Contact Form submission to Flask POST /api/contact
 */

(function () {
  "use strict";

  // 1. Mobile Navigation Drawer
  const navToggle = document.getElementById("navToggle");
  const mobileMenu = document.getElementById("mobileMenu");
  const mobileLinks = document.querySelectorAll(".mobile-link");

  if (navToggle && mobileMenu) {
    navToggle.addEventListener("click", () => {
      const isHidden = mobileMenu.hasAttribute("hidden");
      if (isHidden) {
        mobileMenu.removeAttribute("hidden");
        navToggle.classList.add("is-open");
        navToggle.setAttribute("aria-expanded", "true");
      } else {
        mobileMenu.setAttribute("hidden", "");
        navToggle.classList.remove("is-open");
        navToggle.setAttribute("aria-expanded", "false");
      }
    });

    mobileLinks.forEach((link) => {
      link.addEventListener("click", () => {
        mobileMenu.setAttribute("hidden", "");
        navToggle.classList.remove("is-open");
        navToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // 2. Active Navigation Highlight on Scroll
  const sections = document.querySelectorAll("main section[id]");
  const desktopNavLinks = document.querySelectorAll(".nav-links .nav-link");

  if (sections.length && desktopNavLinks.length && "IntersectionObserver" in window) {
    const navObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const id = entry.target.getAttribute("id");
            desktopNavLinks.forEach((link) => {
              link.classList.toggle("active", link.getAttribute("href") === `#${id}`);
            });
          }
        });
      },
      { rootMargin: "-35% 0px -55% 0px" }
    );

    sections.forEach((sec) => navObserver.observe(sec));
  }

  // 3. Scroll Reveal Animations
  const revealEls = document.querySelectorAll(".reveal");
  if (revealEls.length && "IntersectionObserver" in window) {
    const revealObserver = new IntersectionObserver(
      (entries, observer) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.1 }
    );
    revealEls.forEach((el) => revealObserver.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("is-visible"));
  }

  // 4. Interactive AWS Architecture Layer Inspector
  const LAYER_DETAILS = {
    user: {
      badge: "Layer 1 / 6",
      title: "User & Public Internet",
      desc: "A student, evaluator, or end user opens the EC2 Public IPv4 address in any browser. The HTTP GET request travels over the public internet toward the AWS Region endpoint.",
      proto: "HTTP / TCP",
      target: "Public IPv4 :80",
    },
    igw: {
      badge: "Layer 2 / 6",
      title: "Internet Gateway (IGW)",
      desc: "The Internet Gateway is a horizontally scaled, redundant AWS component attached to the VPC. It performs NAT between the EC2 Public IPv4 and Private IPv4 addresses.",
      proto: "VPC Edge Routing",
      target: "Attached to VPC",
    },
    vpc: {
      badge: "Layer 3 / 6",
      title: "AWS VPC & Route Table",
      desc: "Amazon VPC (10.0.0.0/16) isolates all cloud resources logically. The Public Route Table sends local 10.0.0.0/16 traffic internally and routes 0.0.0.0/0 to the Internet Gateway.",
      proto: "CIDR 10.0.0.0/16",
      target: "0.0.0.0/0 -> IGW",
    },
    subnet: {
      badge: "Layer 4 / 6",
      title: "Public Subnet (10.0.1.0/24)",
      desc: "A subnet associated with the Public Route Table and configured with MapPublicIpOnLaunch=true so EC2 instances launched here receive internet-routable public IPs.",
      proto: "251 Usable IPs",
      target: "Availability Zone A",
    },
    sg: {
      badge: "Layer 5 / 6",
      title: "Security Group Virtual Firewall",
      desc: "Acts as a stateful firewall at the EC2 network interface level. Inbound HTTP (port 80) is allowed for web visitors while SSH (port 22) is locked down to the admin IP.",
      proto: "Stateful Firewall",
      target: "TCP :80 / Restricted :22",
    },
    ec2: {
      badge: "Layer 6 / 6",
      title: "EC2 + Gunicorn + Flask",
      desc: "An Amazon EC2 virtual server runs Linux, systemd, and Gunicorn WSGI workers that serve the Flask CloudDeploy application and /health monitoring endpoint.",
      proto: "WSGI -> Flask",
      target: "t2.micro Linux",
    },
  };

  const archSteps = document.querySelectorAll(".arch-step");
  const inspectorBadge = document.getElementById("inspectorBadge");
  const inspectorTitle = document.getElementById("inspectorTitle");
  const inspectorDesc = document.getElementById("inspectorDesc");
  const inspectorProto = document.getElementById("inspectorProto");
  const inspectorTarget = document.getElementById("inspectorTarget");

  archSteps.forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-layer");
      const info = LAYER_DETAILS[key];
      if (!info) return;

      archSteps.forEach((item) => item.classList.remove("active"));
      btn.classList.add("active");

      inspectorBadge.textContent = info.badge;
      inspectorTitle.textContent = info.title;
      inspectorDesc.textContent = info.desc;
      inspectorProto.textContent = info.proto;
      inspectorTarget.textContent = info.target;
    });
  });

  // 5. Hero /health Endpoint Probe
  const heroHealthBtn = document.getElementById("heroHealthBtn");
  const heroProbeBanner = document.getElementById("heroProbeBanner");
  const heroProbeText = document.getElementById("heroProbeText");

  if (heroHealthBtn && heroProbeBanner && heroProbeText) {
    heroHealthBtn.addEventListener("click", async () => {
      heroProbeBanner.removeAttribute("hidden");
      heroProbeText.textContent = "Probing GET /health ...";
      const started = performance.now();

      try {
        const res = await fetch("/health");
        const elapsed = Math.round(performance.now() - started);
        const data = await res.json();
        heroProbeText.textContent =
          `HTTP ${res.status} (${elapsed}ms) | status=${data.status} | env=${data.environment} | uptime=${data.uptime_seconds}s`;
      } catch (err) {
        heroProbeText.textContent = `Error reaching /health: ${err.message}`;
      }
    });
  }

  // 6. Live Deployment Status Refresh (/api/status)
  const refreshStatusBtn = document.getElementById("refreshStatusBtn");

  async function refreshRuntimeStatus() {
    if (!refreshStatusBtn) return;
    refreshStatusBtn.disabled = true;
    refreshStatusBtn.textContent = "Refreshing...";

    try {
      const res = await fetch("/api/status");
      const payload = await res.json();
      if (!payload.ok || !payload.runtime) return;

      const rt = payload.runtime;
      const updates = {
        deployStatusTitle: rt.status_badge,
        deployStatusReason: `Detection: ${rt.detection_reason}`,
        statusIsAws: rt.is_aws ? "Yes (Verified EC2)" : "No (Local Machine)",
        statusServer: rt.server_software,
        statusHost: `${rt.hostname} (${rt.platform})`,
        statusRegion: rt.aws_region,
        statusTimestamp: rt.timestamp_utc,
        teleHost: rt.hostname,
        telePython: rt.python_version,
        teleRegion: rt.aws_region,
        teleUptime: `${rt.uptime_seconds}s`,
        panelServerName: rt.server_software,
      };

      Object.entries(updates).forEach(([id, val]) => {
        const el = document.getElementById(id);
        if (el) el.textContent = val;
      });

      const modeEl = document.getElementById("statusMode");
      if (modeEl) modeEl.innerHTML = `<code>${rt.mode}</code>`;
    } catch (err) {
      console.error("Failed to refresh runtime status:", err);
    } finally {
      refreshStatusBtn.disabled = false;
      refreshStatusBtn.textContent = "Refresh Status";
    }
  }

  if (refreshStatusBtn) {
    refreshStatusBtn.addEventListener("click", refreshRuntimeStatus);
  }

  // 7. Contact Form Validation & Submission
  const contactForm = document.getElementById("contactForm");
  const submitBtn = document.getElementById("submitContactBtn");
  const submitBtnText = document.getElementById("submitBtnText");
  const formFeedback = document.getElementById("formFeedback");

  function clearFieldErrors() {
    document.querySelectorAll(".field-error").forEach((el) => {
      el.textContent = "";
    });
    document.querySelectorAll(".input-error").forEach((el) => {
      el.classList.remove("input-error");
    });
  }

  function showFieldError(field, message) {
    const errEl = document.getElementById(`error-${field}`);
    const inputEl = document.getElementById(field);
    if (errEl) errEl.textContent = message;
    if (inputEl) inputEl.classList.add("input-error");
  }

  function validateClientSide(data) {
    const errors = {};
    if (!data.name || data.name.trim().length < 2) {
      errors.name = "Please enter your full name (at least 2 characters).";
    }
    const emailPattern = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;
    if (!data.email || !emailPattern.test(data.email.trim())) {
      errors.email = "Please enter a valid email address.";
    }
    if (!data.subject || data.subject.trim().length < 3) {
      errors.subject = "Please enter a subject (at least 3 characters).";
    }
    if (!data.message || data.message.trim().length < 10) {
      errors.message = "Please write a message (at least 10 characters).";
    }
    return errors;
  }

  if (contactForm) {
    contactForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      clearFieldErrors();
      formFeedback.setAttribute("hidden", "");
      formFeedback.className = "form-feedback";

      const formData = {
        name: contactForm.name.value.trim(),
        email: contactForm.email.value.trim(),
        organization: contactForm.organization.value.trim(),
        inquiry_type: contactForm.inquiry_type.value,
        subject: contactForm.subject.value.trim(),
        message: contactForm.message.value.trim(),
      };

      const clientErrors = validateClientSide(formData);
      if (Object.keys(clientErrors).length > 0) {
        Object.entries(clientErrors).forEach(([field, msg]) => showFieldError(field, msg));
        formFeedback.textContent = "Please fix the highlighted fields before submitting.";
        formFeedback.classList.add("is-error");
        formFeedback.removeAttribute("hidden");
        return;
      }

      submitBtn.disabled = true;
      submitBtnText.textContent = "Validating & Sending...";

      try {
        const response = await fetch("/api/contact", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(formData),
        });
        const result = await response.json();

        if (!response.ok || !result.ok) {
          if (result.errors) {
            Object.entries(result.errors).forEach(([field, msg]) => showFieldError(field, msg));
          }
          formFeedback.textContent = result.message || "Submission failed validation.";
          formFeedback.classList.add("is-error");
          formFeedback.removeAttribute("hidden");
          return;
        }

        formFeedback.textContent = result.message;
        formFeedback.classList.add("is-success");
        formFeedback.removeAttribute("hidden");
        contactForm.reset();
      } catch (err) {
        formFeedback.textContent = `Network error while contacting backend: ${err.message}`;
        formFeedback.classList.add("is-error");
        formFeedback.removeAttribute("hidden");
      } finally {
        submitBtn.disabled = false;
        submitBtnText.textContent = "Send Validated Message";
      }
    });
  }
})();
