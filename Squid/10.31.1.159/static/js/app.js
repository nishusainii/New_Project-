/**
 * Innspark Squid Proxy Management Portal - Frontend Application Controller
 * Handles SPA navigation, real-time telemetry, modal controllers, and REST APIs.
 */

document.addEventListener("DOMContentLoaded", () => {
  // Global Application State
  const state = {
    activeTab: "dashboard",
    squidStatus: {},
    users: [],
    groups: [],
    domainLists: [],
    currentDomainList: "ai_domains",
    allowedIps: [],
    ports: [],
    logStreamPaused: false,
    logStreamTimer: null,
    statusPollTimer: null,
    availableFiles: []
  };

  // ----------------------------------------------------------------------------
  // UI Helpers & Toasts
  // ----------------------------------------------------------------------------
  function showToast(message, type = "success") {
    const container = document.getElementById("toastContainer");
    if (!container) return;

    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        ${type === 'success' ? '<polyline points="20 6 9 17 4 12"></polyline>' :
        type === 'error' ? '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line>' :
          '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line>'}
      </svg>
      <span>${message}</span>
    `;

    container.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateX(100%)';
      toast.style.transition = 'all 0.3s ease';
      setTimeout(() => toast.remove(), 300);
    }, 4500);
  }

  // ----------------------------------------------------------------------------
  // Navigation & Tab Switching
  // ----------------------------------------------------------------------------
  function switchTab(tabId) {
    if (!tabId) tabId = "dashboard";
    tabId = tabId.replace("#", "");

    const targetPane = document.getElementById(`tab-${tabId}`);
    if (!targetPane) return;

    // Update active nav links
    document.querySelectorAll(".nav-item").forEach(link => {
      link.classList.toggle("active", link.dataset.tab === tabId);
    });

    // Update active pane
    document.querySelectorAll(".tab-pane").forEach(pane => {
      pane.classList.remove("active");
    });
    targetPane.classList.add("active");

    state.activeTab = tabId;
    window.location.hash = tabId;

    // Trigger tab-specific loaders
    if (tabId === "users") loadUsers();
    else if (tabId === "groups") loadGroups();
    else if (tabId === "domains") loadDomains();
    else if (tabId === "allowed-ips") loadAllowedIps();
    else if (tabId === "ports") loadPorts();
    else if (tabId === "logs") loadLogs();
    else if (tabId === "editor") loadEditableFiles();
    else if (tabId === "backups") loadBackups();
    else if (tabId === "dashboard") loadStatus();
  }

  // Handle hash changes
  window.addEventListener("hashchange", () => {
    switchTab(window.location.hash);
  });

  // Nav click handlers
  document.querySelectorAll(".nav-item").forEach(item => {
    item.addEventListener("click", (e) => {
      e.preventDefault();
      switchTab(item.dataset.tab);
    });
  });

  // Internal hash links
  document.querySelectorAll(".nav-link-hash").forEach(link => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      const hash = link.getAttribute("href");
      switchTab(hash);
      const dropdown = document.getElementById("userDropdownPanel");
      if (dropdown) dropdown.classList.remove("show");
    });
  });

  // User Profile Dropdown
  const avatarToggle = document.getElementById("avatarDropdownToggle");
  const userDropdown = document.getElementById("userDropdownPanel");
  if (avatarToggle && userDropdown) {
    avatarToggle.addEventListener("click", (e) => {
      e.stopPropagation();
      userDropdown.classList.toggle("show");
    });
    document.addEventListener("click", () => {
      userDropdown.classList.remove("show");
    });
  }

  // ----------------------------------------------------------------------------
  // Telemetry & Status Engine
  // ----------------------------------------------------------------------------
  async function loadStatus() {
    try {
      const res = await fetch("/api/status");
      const data = await res.json();
      if (!data.status) return;

      const st = data.status;
      const met = data.metrics || {};
      const an = data.analytics || met.analytics || {};
      state.squidStatus = st;

      // Update Top Bar
      const pulse = document.getElementById("squidPulse");
      const statusText = document.getElementById("squidStatusText");
      if (pulse && statusText) {
        pulse.className = `pulse-indicator ${st.active ? "online" : "offline"}`;
        statusText.textContent = st.active ? "Squid 5.9 Active" : "Squid Inactive";
      }

      const topPid = document.getElementById("squidPid");
      if (topPid) topPid.textContent = st.pid || "N/A";
      const topRam = document.getElementById("squidRam");
      if (topRam) topRam.textContent = `${st.memory_mb} MB`;
      const topPorts = document.getElementById("squidPortCount");
      if (topPorts) {
        const pCount = (st.ports_listening && st.ports_listening.length > 0) ? st.ports_listening.length : (state.ports ? state.ports.length : 1);
        topPorts.textContent = `${pCount} active`;
      }

      // Update Enterprise Hero Banner
      const heroActiveConns = document.getElementById("dashActiveConnections");
      if (heroActiveConns) {
        heroActiveConns.textContent = an.active_connections !== undefined ? `${an.active_connections} active` : "—";
      }

      // Update 6 Enterprise KPI Cards
      const cardUser = document.getElementById("cardUserCount");
      if (cardUser) cardUser.textContent = met.total_users || 0;
      const badgeUser = document.getElementById("badgeUserCount");
      if (badgeUser) badgeUser.textContent = met.total_users || 0;

      const cardGroup = document.getElementById("cardGroupCount");
      if (cardGroup) cardGroup.textContent = met.total_groups || (state.groups ? state.groups.length : 5);

      const cardDomain = document.getElementById("cardDomainCount");
      if (cardDomain) cardDomain.textContent = met.total_domains || 0;
      const badgeDomain = document.getElementById("badgeDomainCount");
      if (badgeDomain) badgeDomain.textContent = met.total_domains || 0;
      const cardDomainList = document.getElementById("cardDomainListCount");
      if (cardDomainList) cardDomainList.textContent = `Across ${met.total_domain_lists || 3} domain lists`;

      const cardIp = document.getElementById("cardIpCount");
      if (cardIp) cardIp.textContent = met.total_allowed_ips || 0;

      const cardLog = document.getElementById("cardLogSize");
      if (cardLog) cardLog.textContent = `${met.access_log_size_mb || 0} MB`;

      const cardPorts = document.getElementById("cardPortsListening");
      if (cardPorts) {
        const pCount = (st.ports_listening && st.ports_listening.length > 0) ? st.ports_listening.length : (state.ports ? state.ports.length : 1);
        cardPorts.textContent = `${pCount} active`;
      }

      // Update Enlarged Traffic Distribution & Status Telemetry Showcase
      if (an.status_distribution && an.status_percentages) {
        const sDist = an.status_distribution;
        const sPct = an.status_percentages;

        // 1. Update 4 Enlarged Status KPI Cards
        const pTunnel = Number(sPct.tcp_tunnel || 0);
        const pMiss = Number(sPct.tcp_miss || 0);
        const pHit = Number(sPct.tcp_hit || 0);
        const pDenied = Number(sPct.tcp_denied || 0);

        const setKpi = (prefix, count, pct) => {
          const elCount = document.getElementById(`stat${prefix}Count`);
          const elPct = document.getElementById(`stat${prefix}Pct`);
          const elFill = document.getElementById(`stat${prefix}Fill`);
          if (elCount) elCount.textContent = (count || 0).toLocaleString();
          if (elPct) elPct.textContent = `${(pct || 0).toFixed(1)}%`;
          if (elFill) elFill.style.width = `${Math.min(pct || 0, 100)}%`;
        };

        setKpi("Tunnel", sDist.tcp_tunnel, pTunnel);
        setKpi("Miss", sDist.tcp_miss, pMiss);
        setKpi("Hit", sDist.tcp_hit, pHit);
        setKpi("Denied", sDist.tcp_denied, pDenied);

        // 2. Update Enlarged SVG Donut Segments (circumference C = 2 * PI * 72 ≈ 452.39)
        const C = 452.39;
        const lTunnel = Math.max(0, (pTunnel / 100) * C);
        const lMiss = Math.max(0, (pMiss / 100) * C);
        const lHit = Math.max(0, (pHit / 100) * C);
        const lDenied = Math.max(0, (pDenied / 100) * C);

        const segTunnel = document.getElementById("donutSegTunnel");
        const segMiss = document.getElementById("donutSegMiss");
        const segHit = document.getElementById("donutSegHit");
        const segDenied = document.getElementById("donutSegDenied");

        if (segTunnel) {
          segTunnel.style.strokeDasharray = `${lTunnel} ${C}`;
          segTunnel.style.strokeDashoffset = "0";
        }
        if (segMiss) {
          segMiss.style.strokeDasharray = `${lMiss} ${C}`;
          segMiss.style.strokeDashoffset = `${-lTunnel}`;
        }
        if (segHit) {
          segHit.style.strokeDasharray = `${lHit} ${C}`;
          segHit.style.strokeDashoffset = `${-(lTunnel + lMiss)}`;
        }
        if (segDenied) {
          segDenied.style.strokeDasharray = `${lDenied} ${C}`;
          segDenied.style.strokeDashoffset = `${-(lTunnel + lMiss + lHit)}`;
        }

        // Donut Center Readout
        const centerPct = document.getElementById("donutCenterPct");
        const centerSub = document.getElementById("donutCenterSub");
        const centerReqs = document.getElementById("donutCenterReqs");

        if (centerPct) centerPct.textContent = `${pTunnel.toFixed(1)}%`;
        if (centerSub) centerSub.textContent = "TUNNEL SLA";
        if (centerReqs) {
          const total = an.sample_lines || (sDist.tcp_tunnel + sDist.tcp_miss + sDist.tcp_hit + sDist.tcp_denied) || 500;
          centerReqs.textContent = `${(sDist.tcp_tunnel || 0).toLocaleString()} / ${total.toLocaleString()} Reqs`;
        }

        // 3. Render Real-Time Traffic Velocity Waveform
        const velocityPoints = (an.traffic_velocity && an.traffic_velocity.length >= 2)
          ? an.traffic_velocity
          : [12, 18, 26, 22, 34, 38, 30, 44, 48, 36, 52, 46, 58, 50];

        const vMax = Math.max(...velocityPoints, 1);
        const vWidth = 360;
        const vHeight = 140;
        const padBottom = 12;
        const padTop = 15;
        const chartHeight = vHeight - padBottom - padTop;
        const nPoints = velocityPoints.length;

        const coords = velocityPoints.map((val, i) => {
          const x = (i / (nPoints - 1)) * vWidth;
          const y = (vHeight - padBottom) - (val / vMax) * chartHeight;
          return { x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10 };
        });

        let lineD = `M ${coords[0].x} ${coords[0].y}`;
        for (let i = 0; i < coords.length - 1; i++) {
          const p0 = coords[i === 0 ? i : i - 1];
          const p1 = coords[i];
          const p2 = coords[i + 1];
          const p3 = coords[i + 2] || p2;

          const cp1x = p1.x + (p2.x - p0.x) / 6;
          const cp1y = p1.y + (p2.y - p0.y) / 6;
          const cp2x = p2.x - (p3.x - p1.x) / 6;
          const cp2y = p2.y - (p3.y - p1.y) / 6;

          lineD += ` C ${cp1x.toFixed(1)} ${cp1y.toFixed(1)}, ${cp2x.toFixed(1)} ${cp2y.toFixed(1)}, ${p2.x.toFixed(1)} ${p2.y.toFixed(1)}`;
        }

        const areaD = `${lineD} L ${vWidth} ${vHeight - padBottom} L 0 ${vHeight - padBottom} Z`;

        const linePathEl = document.getElementById("velocityLinePath");
        const areaPathEl = document.getElementById("velocityAreaPath");
        if (linePathEl) linePathEl.setAttribute("d", lineD);
        if (areaPathEl) areaPathEl.setAttribute("d", areaD);

        const peakEl = document.getElementById("velocityPeakRate");
        if (peakEl) peakEl.textContent = `${an.peak_velocity || vMax} req/slot`;

        const cacheEffEl = document.getElementById("dashCacheEff");
        if (cacheEffEl) cacheEffEl.textContent = `${an.cache_efficiency_pct || 99.2}%`;

        const policyCompEl = document.getElementById("dashPolicyComp");
        if (policyCompEl) policyCompEl.textContent = `${(100 - (pDenied || 0)).toFixed(1)}%`;

        const activeSocketsEl = document.getElementById("dashActiveSockets");
        if (activeSocketsEl) activeSocketsEl.textContent = `${an.active_connections || 390}+`;

        const sampleText = document.getElementById("trafficSampleSize");
        if (sampleText) sampleText.textContent = `Recent ${an.sample_lines || 500} requests`;
      }

      // Update Top Destination Domains
      const topDomainsContainer = document.getElementById("topDomainsList");
      if (topDomainsContainer && an.top_domains) {
        if (an.top_domains.length === 0) {
          topDomainsContainer.innerHTML = `<p class="text-muted text-xs">No recent external domain traffic recorded.</p>`;
        } else {
          topDomainsContainer.innerHTML = an.top_domains.map(d => `
            <div class="top-list-item">
              <div class="top-list-meta">
                <span class="top-list-name font-mono text-cyan">${escapeHtml(d.domain)}</span>
                <span class="top-list-count font-mono">${d.count} reqs (${d.pct}%)</span>
              </div>
              <div class="stat-progress-track mt-1" style="height:4px;">
                <div class="stat-progress-fill cyan" style="width: ${Math.min(d.pct * 2, 100)}%;"></div>
              </div>
            </div>
          `).join("");
        }
      }

      // Update Top Active Users
      const topUsersContainer = document.getElementById("topUsersList");
      if (topUsersContainer && an.top_users) {
        if (an.top_users.length === 0) {
          topUsersContainer.innerHTML = `<p class="text-muted text-xs">No authenticated user traffic in recent sample.</p>`;
        } else {
          topUsersContainer.innerHTML = an.top_users.map(u => `
            <div class="top-list-item">
              <div class="top-list-meta">
                <span class="top-list-name font-semibold text-main">${escapeHtml(u.user)}</span>
                <span class="top-list-count font-mono" style="color:var(--blue-vibrant);">${u.count} requests (${u.pct}%)</span>
              </div>
              <div class="stat-progress-track mt-1" style="height:4px;">
                <div class="stat-progress-fill blue" style="width: ${Math.min(u.pct * 2, 100)}%;"></div>
              </div>
            </div>
          `).join("");
        }
      }

      // Update Live Security & Traffic Audit Stream
      const auditTbody = document.getElementById("dashRecentAuditBody");
      if (auditTbody && an.recent_events) {
        if (an.recent_events.length === 0) {
          auditTbody.innerHTML = `<tr><td colspan="7" class="text-center text-muted">Awaiting traffic events...</td></tr>`;
        } else {
          auditTbody.innerHTML = an.recent_events.map(ev => {
            const is200 = ev.status.includes("200");
            const isDenied = ev.status.includes("DENIED") || ev.status.includes("403");
            const badgeClass = is200 ? "emerald" : isDenied ? "rose" : "purple";
            return `
              <tr>
                <td class="font-mono text-xs text-muted">${escapeHtml(ev.time)}</td>
                <td><span class="badge-tag cyan">${escapeHtml(ev.user)}</span></td>
                <td class="font-mono text-xs">${escapeHtml(ev.client_ip)}</td>
                <td class="font-mono text-xs text-main" style="max-width:220px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${escapeHtml(ev.domain)}">${escapeHtml(ev.domain)}</td>
                <td><span class="badge-tag">${escapeHtml(ev.method)}</span></td>
                <td><span class="badge-tag ${badgeClass} font-mono text-xs">${escapeHtml(ev.status)}</span></td>
                <td class="font-mono text-xs text-muted">${escapeHtml(ev.bytes)} B</td>
              </tr>
            `;
          }).join("");
        }
      }

      // Update Daemon Health Card
      const dashPid = document.getElementById("dashSquidPid");
      if (dashPid) dashPid.textContent = st.pid || "N/A";
      const dashUptime = document.getElementById("dashSquidUptime");
      if (dashUptime) dashUptime.textContent = st.uptime || "N/A";
      const dashMem = document.getElementById("dashSquidMemory");
      if (dashMem) dashMem.textContent = `${st.memory_mb} MB`;
      const dashCpu = document.getElementById("dashSquidCpu");
      if (dashCpu) dashCpu.textContent = `${st.cpu_percent} %`;

      const dashBadge = document.getElementById("dashDaemonBadge");
      if (dashBadge) {
        dashBadge.className = `badge-status ${st.active ? "online" : "offline"}`;
        dashBadge.textContent = st.active ? "RUNNING" : "STOPPED";
      }

    } catch (err) {
      console.error("Telemetry fetch error:", err);
    }
  }

  // ----------------------------------------------------------------------------
  // Proxy Users Management
  // ----------------------------------------------------------------------------
  async function loadUsers() {
    try {
      const res = await fetch("/api/users");
      const data = await res.json();
      state.users = data.users || [];
      state.groups = data.groups || [];

      renderUsersTable(state.users);
      updateUserCountStats(state.users.length);
    } catch (err) {
      showToast("Failed to load proxy users.", "error");
    }
  }

  function renderUsersTable(userList) {
    const tbody = document.getElementById("usersTableBody");
    if (!tbody) return;

    if (userList.length === 0) {
      tbody.innerHTML = `<tr><td colspan="4" class="text-center text-muted">No proxy users found.</td></tr>`;
      return;
    }

    tbody.innerHTML = userList.map(u => {
      const groupBadges = u.groups.length > 0
        ? u.groups.map(g => `<span class="badge-tag cyan">${g}</span>`).join(" ")
        : `<span class="text-muted text-xs">Standard (No extra ACL)</span>`;

      return `
        <tr>
          <td>
            <div style="display: flex; align-items: center; gap: 8px;">
              <span class="user-avatar" style="width: 28px; height: 28px; font-size: 0.75rem;">${u.username[0].toUpperCase()}</span>
              <strong class="font-mono">${escapeHtml(u.username)}</strong>
            </div>
          </td>
          <td>${groupBadges}</td>
          <td><span class="badge-tag">NCSA htpasswd</span></td>
          <td class="text-right">
            <button class="btn btn-secondary btn-sm btn-edit-groups" data-user="${escapeHtml(u.username)}" title="Manage ACL Groups">
              Groups
            </button>
            <button class="btn btn-secondary btn-sm btn-reset-pass" data-user="${escapeHtml(u.username)}" title="Reset Password">
              Password
            </button>
            <button class="btn btn-danger-outline btn-sm btn-delete-user" data-user="${escapeHtml(u.username)}" title="Delete User">
              Delete
            </button>
          </td>
        </tr>
      `;
    }).join("");

    attachUserTableEvents();
  }

  function updateUserCountStats(count) {
    const counter = document.getElementById("userListCountText");
    if (counter) counter.textContent = `Total: ${count} users`;
    const badge = document.getElementById("badgeUserCount");
    if (badge) badge.textContent = count;
  }

  function attachUserTableEvents() {
    // Reset password buttons
    document.querySelectorAll(".btn-reset-pass").forEach(btn => {
      btn.addEventListener("click", () => {
        const username = btn.dataset.user;
        document.getElementById("resetTargetUsername").value = username;
        document.getElementById("resetUserTarget").textContent = username;
        document.getElementById("resetNewPass").value = "";
        openModal("modalResetPassword");
      });
    });

    // Edit groups buttons
    document.querySelectorAll(".btn-edit-groups").forEach(btn => {
      btn.addEventListener("click", () => {
        const username = btn.dataset.user;
        const userObj = state.users.find(u => u.username === username);
        const assigned = userObj ? userObj.groups : [];

        document.getElementById("editGroupsUsername").value = username;
        document.getElementById("editGroupsUserTarget").textContent = username;

        const container = document.getElementById("editGroupsCheckboxes");
        container.innerHTML = state.groups.map(grp => {
          const isChecked = assigned.includes(grp) ? "checked" : "";
          return `
            <label class="checkbox-item">
              <input type="checkbox" name="group" value="${escapeHtml(grp)}" ${isChecked}>
              <span>${escapeHtml(grp)}</span>
            </label>
          `;
        }).join("");

        openModal("modalEditUserGroups");
      });
    });

    // Delete user buttons
    document.querySelectorAll(".btn-delete-user").forEach(btn => {
      btn.addEventListener("click", async () => {
        const username = btn.dataset.user;
        if (!confirm(`Are you sure you want to permanently delete user '${username}'?`)) return;

        try {
          const res = await fetch(`/api/users/${encodeURIComponent(username)}`, { method: "DELETE" });
          const data = await res.json();
          if (data.success) {
            showToast(data.message, "success");
            loadUsers();
          } else {
            showToast(data.error || "Failed to delete user.", "error");
          }
        } catch (err) {
          showToast("Network error deleting user.", "error");
        }
      });
    });
  }

  // Filter Users Search
  const userSearch = document.getElementById("userSearchInput");
  if (userSearch) {
    userSearch.addEventListener("input", (e) => {
      const q = e.target.value.toLowerCase().trim();
      const filtered = state.users.filter(u => u.username.toLowerCase().includes(q));
      renderUsersTable(filtered);
    });
  }

  // Modal: Add User Form Submit
  const formAddUser = document.getElementById("formAddUser");
  if (formAddUser) {
    formAddUser.addEventListener("submit", async (e) => {
      e.preventDefault();
      const username = document.getElementById("newUsername").value.trim();
      const password = document.getElementById("newUserPassword").value.trim();

      const checkedGroups = [];
      document.querySelectorAll("#addUserGroupCheckboxes input[type='checkbox']:checked").forEach(cb => {
        checkedGroups.push(cb.value);
      });

      try {
        const res = await fetch("/api/users", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, password, groups: checkedGroups })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          closeModal("modalAddUser");
          formAddUser.reset();
          loadUsers();
        } else {
          showToast(data.error || "Failed to add user.", "error");
        }
      } catch (err) {
        showToast("Network error creating user.", "error");
      }
    });
  }

  // Modal: Reset Password Form Submit
  const formResetPassword = document.getElementById("formResetPassword");
  if (formResetPassword) {
    formResetPassword.addEventListener("submit", async (e) => {
      e.preventDefault();
      const username = document.getElementById("resetTargetUsername").value;
      const newPassword = document.getElementById("resetNewPass").value.trim();

      try {
        const res = await fetch(`/api/users/${encodeURIComponent(username)}/password`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ password: newPassword })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          closeModal("modalResetPassword");
        } else {
          showToast(data.error || "Failed to reset password.", "error");
        }
      } catch (err) {
        showToast("Network error resetting password.", "error");
      }
    });
  }

  // Modal: Edit User Groups Form Submit
  const formEditUserGroups = document.getElementById("formEditUserGroups");
  if (formEditUserGroups) {
    formEditUserGroups.addEventListener("submit", async (e) => {
      e.preventDefault();
      const username = document.getElementById("editGroupsUsername").value;
      const selectedGroups = [];
      document.querySelectorAll("#editGroupsCheckboxes input[type='checkbox']:checked").forEach(cb => {
        selectedGroups.push(cb.value);
      });

      try {
        const res = await fetch(`/api/users/${encodeURIComponent(username)}/groups`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ groups: selectedGroups })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          closeModal("modalEditUserGroups");
          loadUsers();
        } else {
          showToast(data.error || "Failed to update groups.", "error");
        }
      } catch (err) {
        showToast("Network error updating groups.", "error");
      }
    });
  }

  // ----------------------------------------------------------------------------
  // User Groups & ACLs
  // ----------------------------------------------------------------------------
  async function loadGroups() {
    try {
      const res = await fetch("/api/groups");
      const data = await res.json();
      state.groups = data.groups || [];
      if (data.all_users && Array.isArray(data.all_users)) {
        state.allUsers = data.all_users;
      } else if (state.users && state.users.length > 0) {
        state.allUsers = state.users.map(u => u.username);
      } else {
        state.allUsers = [];
      }

      const container = document.getElementById("groupsContainer");
      if (!container) return;

      if (state.groups.length === 0) {
        container.innerHTML = `<div class="card"><p class="text-muted">No ACL groups configured in /etc/squid/acl/users/.</p></div>`;
        return;
      }

      renderGroupCards();
    } catch (err) {
      showToast("Failed to load user ACL groups.", "error");
    }
  }

  function renderGroupCards() {
    const container = document.getElementById("groupsContainer");
    if (!container) return;

    container.innerHTML = state.groups.map(g => {
      const userChips = g.users.length > 0
        ? g.users.map(u => `<span class="badge-tag cyan">${escapeHtml(u)}</span>`).join(" ")
        : `<span class="text-muted text-xs">No users currently in this group</span>`;

      return `
        <div class="card group-card" id="cardGroup_${escapeHtml(g.name)}" data-group="${escapeHtml(g.name)}">
          <div class="card-header">
            <div class="card-title-icon">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
              </svg>
              <h3>${escapeHtml(g.name)}</h3>
            </div>
            <span class="badge-tag" id="badgeGroupCount_${escapeHtml(g.name)}">${g.users.length} members</span>
          </div>
          <div class="card-body">
            <p class="text-xs text-muted mb-2 font-mono">${escapeHtml(g.filepath)}</p>

            <!-- View Mode Display -->
            <div class="group-view-section" id="viewSection_${escapeHtml(g.name)}">
              <div class="group-chips-display" id="chipsGroup_${escapeHtml(g.name)}" style="display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; min-height: 28px;">
                ${userChips}
              </div>

              <div class="card-footer-actions">
                <button class="btn btn-secondary btn-sm btn-edit-group" data-group="${escapeHtml(g.name)}" title="Edit members of this group">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                    <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
                  </svg>
                  <span>Edit</span>
                </button>
                <button class="btn btn-secondary btn-sm btn-validate-group" title="Validate Squid configuration syntax">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                  <span>Validate</span>
                </button>
                <button class="btn btn-primary btn-sm btn-reload-group" title="Gracefully reload Squid">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="23 4 23 10 17 10"></polyline>
                    <polyline points="1 20 1 14 7 14"></polyline>
                    <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path>
                  </svg>
                  <span>Reload</span>
                </button>
              </div>
            </div>

            <!-- Inline Edit Section -->
            <div class="group-inline-edit" id="editSection_${escapeHtml(g.name)}" style="display: none;">
              <label class="text-xs font-semibold mb-1" style="display:block; color:var(--cyan-neon);">Select Members (Registered Proxy Users):</label>
              <div class="group-user-checkbox-grid" id="checkboxesGroup_${escapeHtml(g.name)}">
                <!-- Dynamically populated checkboxes -->
              </div>

              <label class="text-xs font-semibold mt-2 mb-1" style="display:flex; justify-content:space-between;">
                <span>Usernames (one per line):</span>
                <span class="text-muted" id="countInline_${escapeHtml(g.name)}">${g.users.length} users</span>
              </label>
              <textarea class="code-editor" id="textareaGroup_${escapeHtml(g.name)}" style="min-height: 80px; font-size: 0.8rem;" placeholder="one username per line">${escapeHtml(g.users.join("\n"))}</textarea>

              <div class="card-footer-actions">
                <button class="btn btn-secondary btn-sm btn-cancel-group-edit" data-group="${escapeHtml(g.name)}">
                  Cancel
                </button>
                <button class="btn btn-secondary btn-sm btn-validate-group" title="Validate Squid configuration syntax">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                  <span>Validate</span>
                </button>
                <button class="btn btn-secondary btn-sm btn-reload-group" title="Gracefully reload Squid">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="23 4 23 10 17 10"></polyline>
                    <polyline points="1 20 1 14 7 14"></polyline>
                    <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path>
                  </svg>
                  <span>Reload</span>
                </button>
                <button class="btn btn-primary btn-sm btn-save-group" data-group="${escapeHtml(g.name)}" title="Save changes to group file">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"></path>
                    <polyline points="17 21 17 13 7 13 7 21"></polyline>
                    <polyline points="7 3 7 8 15 8"></polyline>
                  </svg>
                  <span>Save</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      `;
    }).join("");

    attachGroupCardEvents();
  }

  function attachGroupCardEvents() {
    // Edit Button -> opens inline edit mode
    document.querySelectorAll(".btn-edit-group").forEach(btn => {
      btn.addEventListener("click", () => {
        const groupName = btn.dataset.group;
        const groupObj = state.groups.find(g => g.name === groupName);
        if (!groupObj) return;

        const viewSec = document.getElementById(`viewSection_${groupName}`);
        const editSec = document.getElementById(`editSection_${groupName}`);
        const cbContainer = document.getElementById(`checkboxesGroup_${groupName}`);
        const textarea = document.getElementById(`textareaGroup_${groupName}`);
        const countSpan = document.getElementById(`countInline_${groupName}`);
        if (!viewSec || !editSec || !cbContainer || !textarea) return;

        // Build list of all available usernames
        const knownUsers = new Set([...(state.allUsers || []), ...groupObj.users]);
        const sortedUsers = Array.from(knownUsers).sort();

        cbContainer.innerHTML = sortedUsers.map(u => {
          const isChecked = groupObj.users.includes(u) ? "checked" : "";
          return `
            <label class="checkbox-label" style="font-size: 0.8rem; display:flex; align-items:center; gap:6px;">
              <input type="checkbox" value="${escapeHtml(u)}" ${isChecked} class="group-user-cb">
              <span>${escapeHtml(u)}</span>
            </label>
          `;
        }).join("");

        textarea.value = groupObj.users.join("\n");
        if (countSpan) countSpan.textContent = `${groupObj.users.length} users`;

        // Sync checkboxes -> textarea
        const checkboxes = cbContainer.querySelectorAll(".group-user-cb");
        const syncFromCheckboxes = () => {
          const selected = [];
          checkboxes.forEach(cb => {
            if (cb.checked) selected.push(cb.value);
          });
          // Preserve any custom usernames in textarea that aren't in checkboxes
          const rawLines = textarea.value.split("\n").map(s => s.trim()).filter(s => s && !s.startsWith("#"));
          rawLines.forEach(item => {
            if (!sortedUsers.includes(item) && !selected.includes(item)) {
              selected.push(item);
            }
          });
          textarea.value = selected.join("\n");
          if (countSpan) countSpan.textContent = `${selected.length} users`;
        };

        checkboxes.forEach(cb => {
          cb.addEventListener("change", syncFromCheckboxes);
        });

        // Sync textarea -> checkboxes
        textarea.addEventListener("input", () => {
          const lines = textarea.value.split("\n").map(s => s.trim()).filter(s => s && !s.startsWith("#"));
          checkboxes.forEach(cb => {
            cb.checked = lines.includes(cb.value);
          });
          if (countSpan) countSpan.textContent = `${lines.length} users`;
        });

        viewSec.style.display = "none";
        editSec.style.display = "block";
      });
    });

    // Cancel Button -> cancels inline edit mode
    document.querySelectorAll(".btn-cancel-group-edit").forEach(btn => {
      btn.addEventListener("click", () => {
        const groupName = btn.dataset.group;
        const viewSec = document.getElementById(`viewSection_${groupName}`);
        const editSec = document.getElementById(`editSection_${groupName}`);
        if (viewSec && editSec) {
          editSec.style.display = "none";
          viewSec.style.display = "block";
        }
      });
    });

    // Save Button -> saves group members to backend
    document.querySelectorAll(".btn-save-group").forEach(btn => {
      btn.addEventListener("click", async () => {
        const groupName = btn.dataset.group;
        const textarea = document.getElementById(`textareaGroup_${groupName}`);
        if (!textarea) return;

        const users = textarea.value
          .split("\n")
          .map(s => s.trim())
          .filter(s => s && !s.startsWith("#"));

        btn.disabled = true;
        try {
          const res = await fetch(`/api/groups/${encodeURIComponent(groupName)}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ users })
          });
          const data = await res.json();
          if (data.success) {
            showToast(data.message || `Group '${groupName}' saved successfully!`, "success");
            // Update state
            const grp = state.groups.find(g => g.name === groupName);
            if (grp) grp.users = users;

            // Update badge count
            const badgeCount = document.getElementById(`badgeGroupCount_${groupName}`);
            if (badgeCount) badgeCount.textContent = `${users.length} members`;

            // Update chips
            const chipsDiv = document.getElementById(`chipsGroup_${groupName}`);
            if (chipsDiv) {
              chipsDiv.innerHTML = users.length > 0
                ? users.map(u => `<span class="badge-tag cyan">${escapeHtml(u)}</span>`).join(" ")
                : `<span class="text-muted text-xs">No users currently in this group</span>`;
            }

            // Restore view mode
            const viewSec = document.getElementById(`viewSection_${groupName}`);
            const editSec = document.getElementById(`editSection_${groupName}`);
            if (viewSec && editSec) {
              editSec.style.display = "none";
              viewSec.style.display = "block";
            }
          } else {
            showToast(data.error || "Failed to save group.", "error");
          }
        } catch (err) {
          showToast("Network error saving group.", "error");
        } finally {
          btn.disabled = false;
        }
      });
    });

    // Validate Button -> triggers syntax validation
    document.querySelectorAll(".btn-validate-group").forEach(btn => {
      btn.addEventListener("click", () => runSyntaxTest(btn));
    });

    // Reload Button -> triggers safe Squid reload
    document.querySelectorAll(".btn-reload-group").forEach(btn => {
      btn.addEventListener("click", () => triggerSquidReload(btn));
    });
  }

  // Header Validate and Reload Buttons for User Groups Tab
  const btnValidateGroups = document.getElementById("btnValidateGroups");
  if (btnValidateGroups) {
    btnValidateGroups.addEventListener("click", () => runSyntaxTest(btnValidateGroups));
  }

  const btnReloadGroups = document.getElementById("btnReloadGroups");
  if (btnReloadGroups) {
    btnReloadGroups.addEventListener("click", () => triggerSquidReload(btnReloadGroups));
  }

  // Modal: Add New Group Form Setup
  const btnOpenAddGroupModal = document.getElementById("btnOpenAddGroupModal");
  if (btnOpenAddGroupModal) {
    btnOpenAddGroupModal.addEventListener("click", () => {
      const cbContainer = document.getElementById("modalAddGroupCheckboxes");
      if (cbContainer) {
        const users = (state.allUsers && state.allUsers.length > 0) ? state.allUsers : state.users.map(u => u.username);
        cbContainer.innerHTML = users.map(u => `
          <label class="checkbox-label" style="font-size: 0.8rem; display:flex; align-items:center; gap:6px;">
            <input type="checkbox" value="${escapeHtml(u)}" class="add-group-user-cb">
            <span>${escapeHtml(u)}</span>
          </label>
        `).join("");
      }
      openModal("modalAddGroup");
    });
  }

  const formAddGroup = document.getElementById("formAddGroup");
  if (formAddGroup) {
    formAddGroup.addEventListener("submit", async (e) => {
      e.preventDefault();
      const nameInput = document.getElementById("newGroupNameInput");
      const name = nameInput ? nameInput.value.trim() : "";
      if (!name) return;

      const checkedUsers = [];
      document.querySelectorAll(".add-group-user-cb:checked").forEach(cb => {
        checkedUsers.push(cb.value);
      });

      try {
        const res = await fetch("/api/groups", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ name, users: checkedUsers, reload: true })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message || `Group '${name}' created successfully!`, "success");
          closeModal("modalAddGroup");
          formAddGroup.reset();
          loadGroups();
        } else {
          showToast(data.error || "Failed to create group.", "error");
        }
      } catch (err) {
        showToast("Network error creating group.", "error");
      }
    });
  }

  // Modal: Edit Group Validation & Reload Handlers
  const btnModalValidateGroup = document.getElementById("btnModalValidateGroup");
  if (btnModalValidateGroup) {
    btnModalValidateGroup.addEventListener("click", () => runSyntaxTest(btnModalValidateGroup));
  }

  const btnModalReloadGroup = document.getElementById("btnModalReloadGroup");
  if (btnModalReloadGroup) {
    btnModalReloadGroup.addEventListener("click", () => triggerSquidReload(btnModalReloadGroup));
  }

  const formEditGroup = document.getElementById("formEditGroup");
  if (formEditGroup) {
    formEditGroup.addEventListener("submit", async (e) => {
      e.preventDefault();
      const groupName = document.getElementById("editGroupTargetName").value;
      const textarea = document.getElementById("modalEditGroupTextarea");
      if (!groupName || !textarea) return;

      const users = textarea.value
        .split("\n")
        .map(s => s.trim())
        .filter(s => s && !s.startsWith("#"));

      try {
        const res = await fetch(`/api/groups/${encodeURIComponent(groupName)}`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ users })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message || `Group '${groupName}' saved successfully!`, "success");
          closeModal("modalEditGroup");
          loadGroups();
        } else {
          showToast(data.error || "Failed to save group.", "error");
        }
      } catch (err) {
        showToast("Network error saving group.", "error");
      }
    });
  }

  const btnModalSaveReloadGroup = document.getElementById("btnModalSaveReloadGroup");
  if (btnModalSaveReloadGroup) {
    btnModalSaveReloadGroup.addEventListener("click", async () => {
      const groupName = document.getElementById("editGroupTargetName").value;
      const textarea = document.getElementById("modalEditGroupTextarea");
      if (!groupName || !textarea) return;

      const users = textarea.value
        .split("\n")
        .map(s => s.trim())
        .filter(s => s && !s.startsWith("#"));

      try {
        const res = await fetch(`/api/groups/${encodeURIComponent(groupName)}`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ users, reload: true })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message || `Group '${groupName}' saved and Squid reloaded!`, "success");
          closeModal("modalEditGroup");
          loadGroups();
        } else {
          showToast(data.error || "Failed to save group.", "error");
        }
      } catch (err) {
        showToast("Network error saving group.", "error");
      }
    });
  }

  // ----------------------------------------------------------------------------
  // Domain Policies & ACL Lists
  // ----------------------------------------------------------------------------
  async function loadDomains() {
    try {
      const res = await fetch("/api/domains");
      const data = await res.json();
      state.domainLists = data.domain_lists || [];

      renderDomainPills();
      renderCurrentDomainTable();
    } catch (err) {
      showToast("Failed to load domain policies.", "error");
    }
  }

  function renderDomainPills() {
    const pillsContainer = document.getElementById("domainListPills");
    if (!pillsContainer) return;

    pillsContainer.innerHTML = state.domainLists.map(dl => {
      const isActive = dl.name === state.currentDomainList ? "active" : "";
      return `
        <button class="domain-pill ${isActive}" data-list="${escapeHtml(dl.name)}">
          ${escapeHtml(dl.name)} (${dl.domains.length})
        </button>
      `;
    }).join("");

    pillsContainer.querySelectorAll(".domain-pill").forEach(pill => {
      pill.addEventListener("click", () => {
        state.currentDomainList = pill.dataset.list;
        renderDomainPills();
        renderCurrentDomainTable();
      });
    });
  }

  function renderCurrentDomainTable() {
    const tbody = document.getElementById("domainTableBody");
    const stats = document.getElementById("domainListStats");
    if (!tbody) return;

    const currentList = state.domainLists.find(dl => dl.name === state.currentDomainList);
    if (!currentList) {
      tbody.innerHTML = `<tr><td colspan="3" class="text-center text-muted">Select a domain list above.</td></tr>`;
      return;
    }

    const domains = currentList.domains || [];
    if (stats) stats.textContent = `${domains.length} domains in ${currentList.name}`;

    if (domains.length === 0) {
      tbody.innerHTML = `<tr><td colspan="3" class="text-center text-muted">No domains configured in this list.</td></tr>`;
      return;
    }

    tbody.innerHTML = domains.map(d => {
      const isSubdomainWildcard = d.startsWith(".");
      const scopeBadge = isSubdomainWildcard
        ? `<span class="badge-tag purple">Domain & All Subdomains</span>`
        : `<span class="badge-tag">Exact Host Only</span>`;

      return `
        <tr>
          <td><strong class="font-mono text-cyan">${escapeHtml(d)}</strong></td>
          <td>${scopeBadge}</td>
          <td class="text-right">
            <button class="btn btn-danger-outline btn-sm btn-delete-domain" data-domain="${escapeHtml(d)}" data-list="${escapeHtml(currentList.name)}">
              Remove
            </button>
          </td>
        </tr>
      `;
    }).join("");

    // Attach delete domain events
    document.querySelectorAll(".btn-delete-domain").forEach(btn => {
      btn.addEventListener("click", async () => {
        const dom = btn.dataset.domain;
        const listName = btn.dataset.list;
        if (!confirm(`Remove '${dom}' from '${listName}'?`)) return;

        try {
          const res = await fetch(`/api/domains/${encodeURIComponent(listName)}`, {
            method: "DELETE",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ domain: dom })
          });
          const data = await res.json();
          if (data.success) {
            showToast(data.message, "success");
            loadDomains();
          } else {
            showToast(data.error || "Failed to remove domain.", "error");
          }
        } catch (err) {
          showToast("Network error removing domain.", "error");
        }
      });
    });
  }

  // Filter Domains Search
  const domainSearch = document.getElementById("domainSearchInput");
  if (domainSearch) {
    domainSearch.addEventListener("input", (e) => {
      const q = e.target.value.toLowerCase().trim();
      const currentList = state.domainLists.find(dl => dl.name === state.currentDomainList);
      if (!currentList) return;

      const filtered = currentList.domains.filter(d => d.toLowerCase().includes(q));
      const tbody = document.getElementById("domainTableBody");
      if (filtered.length === 0) {
        tbody.innerHTML = `<tr><td colspan="3" class="text-center text-muted">No matching domains found.</td></tr>`;
      } else {
        tbody.innerHTML = filtered.map(d => `
          <tr>
            <td><strong class="font-mono text-cyan">${escapeHtml(d)}</strong></td>
            <td><span class="badge-tag">${d.startsWith(".") ? "Wildcard Subdomains" : "Exact Host"}</span></td>
            <td class="text-right">
              <button class="btn btn-danger-outline btn-sm btn-delete-domain" data-domain="${escapeHtml(d)}" data-list="${escapeHtml(currentList.name)}">
                Remove
              </button>
            </td>
          </tr>
        `).join("");
      }
    });
  }

  // Modal: Add Domain
  const btnOpenAddDomainModal = document.getElementById("btnOpenAddDomainModal");
  if (btnOpenAddDomainModal) {
    btnOpenAddDomainModal.addEventListener("click", () => {
      const select = document.getElementById("addDomainTargetList");
      select.innerHTML = state.domainLists.map(dl => `
        <option value="${escapeHtml(dl.name)}" ${dl.name === state.currentDomainList ? "selected" : ""}>
          ${escapeHtml(dl.name)}
        </option>
      `).join("");
      document.getElementById("addDomainInput").value = "";
      openModal("modalAddDomain");
    });
  }

  const formAddDomain = document.getElementById("formAddDomain");
  if (formAddDomain) {
    formAddDomain.addEventListener("submit", async (e) => {
      e.preventDefault();
      const targetList = document.getElementById("addDomainTargetList").value;
      const domain = document.getElementById("addDomainInput").value.trim();

      try {
        const res = await fetch(`/api/domains/${encodeURIComponent(targetList)}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ domain })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          closeModal("modalAddDomain");
          loadDomains();
        } else {
          showToast(data.error || "Failed to add domain.", "error");
        }
      } catch (err) {
        showToast("Network error adding domain.", "error");
      }
    });
  }

  // ----------------------------------------------------------------------------
  // Allowed IPs & Subnets
  // ----------------------------------------------------------------------------
  async function loadAllowedIps() {
    try {
      const res = await fetch("/api/allowed-ips");
      const data = await res.json();
      state.allowedIps = data.ips || [];

      const tbody = document.getElementById("allowedIpsTableBody");
      if (!tbody) return;

      if (state.allowedIps.length === 0) {
        tbody.innerHTML = `<tr><td colspan="3" class="text-center text-muted">No allowed IPs configured.</td></tr>`;
        return;
      }

      tbody.innerHTML = state.allowedIps.map(ip => {
        const isSubnet = ip.includes("/");
        return `
          <tr>
            <td><strong class="font-mono text-cyan">${escapeHtml(ip)}</strong></td>
            <td><span class="badge-tag ${isSubnet ? 'purple' : 'cyan'}">${isSubnet ? 'Subnet CIDR' : 'Single Host IP'}</span></td>
            <td>
              <button class="btn btn-danger-outline btn-sm btn-delete-ip" data-ip="${escapeHtml(ip)}">
                Remove
              </button>
            </td>
          </tr>
        `;
      }).join("");

      document.querySelectorAll(".btn-delete-ip").forEach(btn => {
        btn.addEventListener("click", async () => {
          const ip = btn.dataset.ip;
          if (!confirm(`Remove '${ip}' from allowed IPs?`)) return;

          try {
            const res = await fetch("/api/allowed-ips", {
              method: "DELETE",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ ip })
            });
            const data = await res.json();
            if (data.success) {
              showToast(data.message, "success");
              loadAllowedIps();
            } else {
              showToast(data.error || "Failed to remove IP.", "error");
            }
          } catch (err) {
            showToast("Network error removing IP.", "error");
          }
        });
      });

    } catch (err) {
      showToast("Failed to load allowed IPs.", "error");
    }
  }

  const btnOpenAddIpModal = document.getElementById("btnOpenAddIpModal");
  if (btnOpenAddIpModal) {
    btnOpenAddIpModal.addEventListener("click", () => {
      document.getElementById("newIpInput").value = "";
      openModal("modalAddIp");
    });
  }

  const formAddIp = document.getElementById("formAddIp");
  if (formAddIp) {
    formAddIp.addEventListener("submit", async (e) => {
      e.preventDefault();
      const ip = document.getElementById("newIpInput").value.trim();

      try {
        const res = await fetch("/api/allowed-ips", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ip })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          closeModal("modalAddIp");
          loadAllowedIps();
        } else {
          showToast(data.error || "Failed to add IP.", "error");
        }
      } catch (err) {
        showToast("Network error adding IP.", "error");
      }
    });
  }

  // ----------------------------------------------------------------------------
  // Multi-Port & Egress Routing Visualizer
  // ----------------------------------------------------------------------------
  async function loadPorts() {
    try {
      const res = await fetch("/api/ports");
      const data = await res.json();
      state.ports = data.ports || [];

      // Render Dashboard Preview
      const dashTbody = document.getElementById("dashPortsPreviewBody");
      if (dashTbody) {
        dashTbody.innerHTML = state.ports.map(p => `
          <tr>
            <td><span class="badge-tag cyan font-mono">${p.port}</span></td>
            <td><strong>${escapeHtml(p.name)}</strong></td>
            <td class="font-mono text-emerald">${escapeHtml(p.outgoing_ip)}</td>
          </tr>
        `).join("");
      }

      // Render Full Ports Table
      const fullTbody = document.getElementById("fullPortsTableBody");
      if (fullTbody) {
        fullTbody.innerHTML = state.ports.map(p => {
          const aclBadges = p.allowed_groups.map(g => `<span class="badge-tag">${g}</span>`).join(" ");
          return `
            <tr>
              <td><span class="badge-tag cyan font-mono" style="font-size: 0.9rem; font-weight: 700;">:${p.port}</span></td>
              <td class="font-mono">${escapeHtml(p.listen_ip)}</td>
              <td><strong class="font-mono text-emerald">${escapeHtml(p.outgoing_ip)}</strong></td>
              <td>${aclBadges}</td>
              <td class="text-secondary">${escapeHtml(p.purpose)}</td>
            </tr>
          `;
        }).join("");
      }

      // Update Dynamic Counts and Subtitles
      const pCount = state.ports.length;
      const subHeader = document.getElementById("portsHeaderSubtitle");
      if (subHeader) {
        subHeader.textContent = `${pCount} active listening port${pCount === 1 ? '' : 's'} with dedicated outbound egress IP addresses`;
      }
      const viewAll = document.getElementById("dashPortsViewAllLink");
      if (viewAll) {
        viewAll.textContent = `View All ${pCount} Port${pCount === 1 ? '' : 's'}`;
      }
      const cardPortsEl = document.getElementById("cardPortsListening");
      if (cardPortsEl) {
        cardPortsEl.textContent = `${pCount} active`;
      }
      const topPortsEl = document.getElementById("squidPortCount");
      if (topPortsEl) {
        topPortsEl.textContent = `${pCount} active`;
      }

    } catch (err) {
      console.error("Ports loading error:", err);
    }
  }

  // ----------------------------------------------------------------------------
  // Live Access Log Stream
  // ----------------------------------------------------------------------------
  async function loadLogs() {
    const lines = document.getElementById("logLineCount")?.value || 100;
    const query = document.getElementById("logSearchInput")?.value.trim() || "";

    try {
      let url = `/api/logs?lines=${lines}`;
      if (query) url += `&q=${encodeURIComponent(query)}`;

      const res = await fetch(url);
      const data = await res.json();
      const logs = data.logs || [];

      const tbody = document.getElementById("logsTableBody");
      if (!tbody) return;

      if (logs.length === 0) {
        tbody.innerHTML = `<tr><td colspan="7" class="text-center text-muted">No recent log entries matching filter.</td></tr>`;
        return;
      }

      tbody.innerHTML = logs.map(l => {
        let statusClass = "s200";
        if (l.status.includes("403") || l.status.includes("DENIED")) statusClass = "s403";
        else if (l.status.includes("407")) statusClass = "s407";

        return `
          <tr>
            <td class="text-muted">${escapeHtml(l.time)}</td>
            <td class="text-cyan">${escapeHtml(l.client_ip)}</td>
            <td><strong>${escapeHtml(l.user)}</strong></td>
            <td><span class="badge-tag">${escapeHtml(l.method)}</span></td>
            <td><span class="status-badge ${statusClass}">${escapeHtml(l.status)}</span></td>
            <td style="max-width: 320px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${escapeHtml(l.url)}">
              ${escapeHtml(l.url)}
            </td>
            <td class="text-muted">${escapeHtml(l.bytes)} B</td>
          </tr>
        `;
      }).join("");

    } catch (err) {
      console.error("Log fetch error:", err);
    }
  }

  // Toggle log stream pause
  const btnTogglePause = document.getElementById("btnToggleLogPause");
  if (btnTogglePause) {
    btnTogglePause.addEventListener("click", () => {
      state.logStreamPaused = !state.logStreamPaused;
      document.getElementById("logPauseLabel").textContent = state.logStreamPaused ? "▶ Resume Stream" : "⏸ Pause Stream";
      btnTogglePause.classList.toggle("btn-primary", state.logStreamPaused);
      showToast(state.logStreamPaused ? "Log streaming paused." : "Log streaming resumed.", "info");
    });
  }

  const btnRefreshLogs = document.getElementById("btnRefreshLogs");
  if (btnRefreshLogs) {
    btnRefreshLogs.addEventListener("click", () => loadLogs());
  }

  // Auto-stream log interval (every 3 seconds when on logs tab)
  setInterval(() => {
    if (state.activeTab === "logs" && !state.logStreamPaused) {
      loadLogs();
    }
  }, 3000);

  // ----------------------------------------------------------------------------
  // ----------------------------------------------------------------------------
  // Direct File & Directory Management
  // ----------------------------------------------------------------------------
  async function loadEditableFiles() {
    try {
      const res = await fetch("/api/files");
      const data = await res.json();
      state.availableFiles = data.files || [];
      state.availableDirectories = data.directories || ["/etc/squid"];

      const select = document.getElementById("editorFileSelect");
      if (!select) return;

      select.innerHTML = state.availableFiles.map(f => `
        <option value="${escapeHtml(f.id)}">${escapeHtml(f.label)}</option>
      `).join("");

      if (state.availableFiles.length > 0) {
        select.value = state.availableFiles[0].id;
        loadSelectedFileContent(state.availableFiles[0].id);
      } else {
        document.getElementById("fileEditorArea").value = "";
        document.getElementById("editorFilePath").textContent = "No files found";
      }

      select.onchange = (e) => {
        loadSelectedFileContent(e.target.value);
      };

    } catch (err) {
      showToast("Failed to load file list for editor.", "error");
    }
  }

  async function loadSelectedFileContent(fileId) {
    const pathIndicator = document.getElementById("editorFilePath");
    const editor = document.getElementById("fileEditorArea");
    const delBtn = document.getElementById("btnEditorDeleteFile");

    const fileObj = state.availableFiles.find(f => f.id === fileId || f.path === fileId);
    state.currentEditingFile = fileObj;

    if (delBtn) {
      delBtn.disabled = false;
      delBtn.style.opacity = (fileObj && fileObj.deletable) ? "1" : "0.75";
      delBtn.title = (fileObj && fileObj.deletable) ? "Delete this file" : "Protected core system file (click for details)";
    }

    try {
      const res = await fetch(`/api/files/${encodeURIComponent(fileId)}`);
      const data = await res.json();
      if (data.success) {
        editor.value = data.content;
        pathIndicator.textContent = data.path;
      } else {
        showToast(data.error || "Failed to load file.", "error");
      }
    } catch (err) {
      showToast("Network error reading file.", "error");
    }
  }

  // Button: Open Create File Modal
  const btnOpenCreateFileModal = document.getElementById("btnOpenCreateFileModal");
  if (btnOpenCreateFileModal) {
    btnOpenCreateFileModal.addEventListener("click", () => {
      const parentSelect = document.getElementById("createFileParentDir");
      const dirs = state.availableDirectories.length > 0 ? state.availableDirectories : ["/etc/squid", "/etc/squid/acl/domains", "/etc/squid/acl/users", "/etc/squid/acl/ips"];
      parentSelect.innerHTML = dirs.map(d => `<option value="${escapeHtml(d)}">${escapeHtml(d)}</option>`).join("");
      document.getElementById("createFileName").value = "";
      document.getElementById("createFileContent").value = "";
      openModal("modalCreateFile");
    });
  }

  // Form: Create File Submit
  const formCreateFile = document.getElementById("formCreateFile");
  if (formCreateFile) {
    formCreateFile.addEventListener("submit", async (e) => {
      e.preventDefault();
      const parent_dir = document.getElementById("createFileParentDir").value;
      const filename = document.getElementById("createFileName").value.trim();
      const content = document.getElementById("createFileContent").value;

      try {
        const res = await fetch("/api/files/create", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ parent_dir, filename, content })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          closeModal("modalCreateFile");
          await loadEditableFiles();
          // Select newly created file
          const targetPath = `${parent_dir}/${filename}`.replace("//", "/");
          const targetItem = state.availableFiles.find(f => f.path === targetPath);
          if (targetItem) {
            document.getElementById("editorFileSelect").value = targetItem.id;
            loadSelectedFileContent(targetItem.id);
          }
        } else {
          showToast(data.error || "Failed to create file.", "error");
        }
      } catch (err) {
        showToast("Network error creating file.", "error");
      }
    });
  }

  // Button: Open Create Directory Modal
  const btnOpenCreateDirModal = document.getElementById("btnOpenCreateDirModal");
  if (btnOpenCreateDirModal) {
    btnOpenCreateDirModal.addEventListener("click", () => {
      const parentSelect = document.getElementById("createDirParentDir");
      const dirs = state.availableDirectories.length > 0 ? state.availableDirectories : ["/etc/squid", "/etc/squid/acl"];
      parentSelect.innerHTML = dirs.map(d => `<option value="${escapeHtml(d)}">${escapeHtml(d)}</option>`).join("");
      document.getElementById("createDirName").value = "";
      openModal("modalCreateDir");
    });
  }

  // Form: Create Directory Submit
  const formCreateDir = document.getElementById("formCreateDir");
  if (formCreateDir) {
    formCreateDir.addEventListener("submit", async (e) => {
      e.preventDefault();
      const parent_dir = document.getElementById("createDirParentDir").value;
      const dirname = document.getElementById("createDirName").value.trim();

      try {
        const res = await fetch("/api/directories/create", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ parent_dir, dirname })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          closeModal("modalCreateDir");
          loadEditableFiles();
        } else {
          showToast(data.error || "Failed to create directory.", "error");
        }
      } catch (err) {
        showToast("Network error creating directory.", "error");
      }
    });
  }

  // Button: Delete File
  const btnEditorDeleteFile = document.getElementById("btnEditorDeleteFile");
  if (btnEditorDeleteFile) {
    btnEditorDeleteFile.addEventListener("click", () => {
      if (!state.currentEditingFile) {
        showToast("No file selected.", "info");
        return;
      }
      if (!state.currentEditingFile.deletable) {
        alert(`Protected Core Configuration:\n\n'${state.currentEditingFile.path}' is a protected system configuration file (like squid.conf or password) and cannot be deleted to prevent disrupting Squid.\n\nTo delete a file, select any ACL or custom list file from the dropdown (e.g. from /etc/squid/acl/ or a file you created).`);
        return;
      }
      document.getElementById("deleteTargetFileName").textContent = state.currentEditingFile.path;
      openModal("modalConfirmDeleteFile");
    });
  }

  // Button: Confirm Delete File Action
  const btnConfirmDoDelete = document.getElementById("btnConfirmDoDelete");
  if (btnConfirmDoDelete) {
    btnConfirmDoDelete.addEventListener("click", async () => {
      if (!state.currentEditingFile) return;

      btnConfirmDoDelete.disabled = true;
      try {
        const res = await fetch("/api/files/delete", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ path: state.currentEditingFile.path })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          closeModal("modalConfirmDeleteFile");
          await loadEditableFiles();
        } else {
          showToast(data.error || "Failed to delete file.", "error");
        }
      } catch (err) {
        showToast("Network error deleting file.", "error");
      } finally {
        btnConfirmDoDelete.disabled = false;
      }
    });
  }

  // Button: Open Delete Directory Modal
  const btnOpenDeleteDirModal = document.getElementById("btnOpenDeleteDirModal");
  if (btnOpenDeleteDirModal) {
    btnOpenDeleteDirModal.addEventListener("click", () => {
      const select = document.getElementById("deleteDirSelect");
      const protectedDirs = [
        "/etc/squid", "/etc/squid/acl", "/etc/squid/acl/domains",
        "/etc/squid/acl/users", "/etc/squid/acl/ips", "/etc/squid/conf.d"
      ];
      const dirs = state.availableDirectories || [];
      if (dirs.length === 0) {
        showToast("No directories found.", "error");
        return;
      }
      select.innerHTML = dirs.map(d => {
        const isProt = protectedDirs.includes(d);
        return `<option value="${escapeHtml(d)}" ${isProt ? 'data-protected="true"' : ''}>${escapeHtml(d)} ${isProt ? '(Protected Core Folder)' : ''}</option>`;
      }).join("");
      openModal("modalDeleteDir");
    });
  }

  // Form: Delete Directory Submit
  const formDeleteDir = document.getElementById("formDeleteDir");
  if (formDeleteDir) {
    formDeleteDir.addEventListener("submit", async (e) => {
      e.preventDefault();
      const select = document.getElementById("deleteDirSelect");
      const targetDir = select.value;
      const opt = select.options[select.selectedIndex];
      if (opt && opt.dataset.protected === "true") {
        alert(`Protected Core Directory:\n\n'${targetDir}' is a core system directory and cannot be deleted.`);
        return;
      }

      if (!confirm(`Permanently delete directory '${targetDir}'?`)) return;

      try {
        const res = await fetch("/api/directories/delete", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ path: targetDir })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          closeModal("modalDeleteDir");
          await loadEditableFiles();
        } else {
          showToast(data.error || "Failed to delete directory.", "error");
        }
      } catch (err) {
        showToast("Network error deleting directory.", "error");
      }
    });
  }

  // Save File Button
  const btnEditorSave = document.getElementById("btnEditorSave");
  if (btnEditorSave) {
    btnEditorSave.addEventListener("click", async () => {
      const select = document.getElementById("editorFileSelect");
      const editor = document.getElementById("fileEditorArea");
      const fileId = select.value;
      const content = editor.value;

      btnEditorSave.disabled = true;
      btnEditorSave.innerHTML = `<span>Saving & Reconfiguring...</span>`;

      try {
        const res = await fetch(`/api/files/${encodeURIComponent(fileId)}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ content })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
        } else {
          showToast(data.error || "Save rejected: Syntax check failed.", "error");
        }
      } catch (err) {
        showToast("Network error saving file.", "error");
      } finally {
        btnEditorSave.disabled = false;
        btnEditorSave.innerHTML = `
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"></path>
          </svg>
          <span>Save & Reconfigure Squid</span>
        `;
      }
    });
  }

  // ----------------------------------------------------------------------------
  // Syntax Testing & Safe Reload Global Utilities
  // ----------------------------------------------------------------------------
  const btnEditorTestSyntax = document.getElementById("btnEditorTestSyntax");
  const btnSyntaxCheck = document.getElementById("btnSyntaxCheck");

  async function runSyntaxTest(btn = null) {
    if (btn) btn.disabled = true;
    try {
      showToast("Validating Squid configuration syntax...", "info");
      const res = await fetch("/api/squid/parse", { method: "POST" });
      const data = await res.json();
      if (data.valid) {
        showToast("Syntax Check Passed! Squid configuration is 100% valid.", "success");
      } else {
        alert("Syntax Validation Error:\n\n" + data.output);
        showToast("Squid configuration syntax check reported issues.", "error");
      }
    } catch (err) {
      showToast("Network error running syntax check.", "error");
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  if (btnEditorTestSyntax) btnEditorTestSyntax.addEventListener("click", () => runSyntaxTest(btnEditorTestSyntax));
  if (btnSyntaxCheck) btnSyntaxCheck.addEventListener("click", () => runSyntaxTest(btnSyntaxCheck));

  // Safe Reload Global Utility
  const btnGracefulReload = document.getElementById("btnGracefulReload");

  async function triggerSquidReload(btn = null) {
    if (btn) btn.disabled = true;
    try {
      showToast("Gracefully reloading Squid with zero connection loss...", "info");
      const res = await fetch("/api/squid/reload", { method: "POST" });
      const data = await res.json();
      if (data.success) {
        showToast(data.message || "Squid configuration gracefully reloaded.", "success");
      } else {
        showToast(data.error || "Reload failed.", "error");
      }
    } catch (err) {
      showToast("Network error triggering reload.", "error");
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  if (btnGracefulReload) {
    btnGracefulReload.addEventListener("click", () => triggerSquidReload(btnGracefulReload));
  }

  // ----------------------------------------------------------------------------
  // Backups & Restore (With 5-Snapshot Policy)
  // ----------------------------------------------------------------------------
  async function loadBackups() {
    try {
      const res = await fetch("/api/backups");
      const data = await res.json();
      const active = data.active || [];
      const archives = data.archives || [];

      // Render Active Backups
      const activeTbody = document.getElementById("activeBackupsTableBody");
      if (activeTbody) {
        if (active.length === 0) {
          activeTbody.innerHTML = `<tr><td colspan="4" class="text-center text-muted">No snapshots created yet.</td></tr>`;
        } else {
          activeTbody.innerHTML = active.map(b => `
            <tr>
              <td><strong class="font-mono text-cyan">${escapeHtml(b.timestamp)}</strong></td>
              <td>${escapeHtml(b.description)}</td>
              <td><span class="badge-tag">${b.files ? b.files.join(", ") : "All Configs"}</span></td>
              <td class="text-right">
                <button class="btn btn-primary btn-sm btn-restore-backup" data-id="${escapeHtml(b.id)}">
                  Extract & Restore
                </button>
              </td>
            </tr>
          `).join("");

          document.querySelectorAll(".btn-restore-backup").forEach(btn => {
            btn.addEventListener("click", async () => {
              const id = btn.dataset.id;
              if (!confirm(`Warning: Are you sure you want to extract and restore snapshot '${id}'? This will revert configuration files and safely reconfigure Squid.`)) return;

              try {
                const res = await fetch("/api/backups/restore", {
                  method: "POST",
                  headers: { "Content-Type": "application/json" },
                  body: JSON.stringify({ backup_id: id })
                });
                const resData = await res.json();
                if (resData.success) {
                  showToast(resData.message, "success");
                  loadBackups();
                } else {
                  showToast(resData.error || "Restore failed.", "error");
                }
              } catch (err) {
                showToast("Network error restoring backup.", "error");
              }
            });
          });
        }
      }

      // Render Archived Backups
      const archTbody = document.getElementById("archivedBackupsTableBody");
      if (archTbody) {
        if (archives.length === 0) {
          archTbody.innerHTML = `<tr><td colspan="3" class="text-center text-muted">No older archives. Only recent active snapshots in retention.</td></tr>`;
        } else {
          archTbody.innerHTML = archives.map(a => `
            <tr>
              <td class="font-mono text-emerald">${escapeHtml(a.filename)}</td>
              <td class="text-muted">${a.size_kb} KB</td>
              <td class="text-muted">${escapeHtml(a.created_at)}</td>
            </tr>
          `).join("");
        }
      }

    } catch (err) {
      showToast("Failed to load backups.", "error");
    }
  }

  const btnCreateManualBackup = document.getElementById("btnCreateManualBackup");
  if (btnCreateManualBackup) {
    btnCreateManualBackup.addEventListener("click", async () => {
      const desc = prompt("Enter a description for this backup snapshot:", "Manual snapshot via Web Portal");
      if (!desc) return;

      try {
        const res = await fetch("/api/backups", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ description: desc })
        });
        const data = await res.json();
        if (data.success) {
          showToast("Snapshot created successfully (5-retention policy applied).", "success");
          loadBackups();
        } else {
          showToast("Failed to create snapshot.", "error");
        }
      } catch (err) {
        showToast("Network error creating snapshot.", "error");
      }
    });
  }

  // ----------------------------------------------------------------------------
  // SARG Analytics Trigger
  // ----------------------------------------------------------------------------
  const btnTriggerSarg = document.getElementById("btnTriggerSarg");
  if (btnTriggerSarg) {
    btnTriggerSarg.addEventListener("click", async () => {
      btnTriggerSarg.disabled = true;
      try {
        const res = await fetch("/api/sarg/generate", { method: "POST" });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          // Refresh iframe after 6 seconds
          setTimeout(() => {
            const iframe = document.getElementById("sargIframe");
            if (iframe) iframe.src = "/sarg/?" + new Date().getTime();
          }, 6000);
        } else {
          showToast(data.error || "Failed to trigger SARG.", "error");
        }
      } catch (err) {
        showToast("Network error triggering SARG.", "error");
      } finally {
        setTimeout(() => { btnTriggerSarg.disabled = false; }, 3000);
      }
    });
  }

  // ----------------------------------------------------------------------------
  // Portal Admin Settings
  // ----------------------------------------------------------------------------
  const formChangeAdminPass = document.getElementById("formChangeAdminPass");
  if (formChangeAdminPass) {
    formChangeAdminPass.addEventListener("submit", async (e) => {
      e.preventDefault();
      const current = document.getElementById("currentAdminPass").value;
      const newPass = document.getElementById("newAdminPass").value;
      const confirmPass = document.getElementById("confirmAdminPass").value;

      if (newPass !== confirmPass) {
        showToast("New passwords do not match.", "error");
        return;
      }

      try {
        const res = await fetch("/api/settings/password", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ current_password: current, new_password: newPass })
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, "success");
          formChangeAdminPass.reset();
        } else {
          showToast(data.error || "Failed to update password.", "error");
        }
      } catch (err) {
        showToast("Network error updating password.", "error");
      }
    });
  }

  // ----------------------------------------------------------------------------
  // Modal Utilities
  // ----------------------------------------------------------------------------
  function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.classList.add("show");
  }

  function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.classList.remove("show");
  }

  document.querySelectorAll(".btn-close-modal, .btn-cancel-modal").forEach(btn => {
    btn.addEventListener("click", () => {
      btn.closest(".modal-overlay").classList.remove("show");
    });
  });

  document.querySelectorAll(".modal-overlay").forEach(overlay => {
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) overlay.classList.remove("show");
    });
  });

  // Open Add User Modal Handler
  const btnOpenAddUser = document.getElementById("btnOpenAddUserModal");
  if (btnOpenAddUser) {
    btnOpenAddUser.addEventListener("click", () => {
      const container = document.getElementById("addUserGroupCheckboxes");
      container.innerHTML = state.groups.map(grp => `
        <label class="checkbox-item">
          <input type="checkbox" name="group" value="${escapeHtml(grp)}">
          <span>${escapeHtml(grp)}</span>
        </label>
      `).join("");
      document.getElementById("newUsername").value = "";
      document.getElementById("newUserPassword").value = "";
      openModal("modalAddUser");
    });
  }

  function escapeHtml(str) {
    if (!str) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }


  const btnRefreshDashboard = document.getElementById("btnRefreshDashboard");
  if (btnRefreshDashboard) {
    btnRefreshDashboard.addEventListener("click", async () => {
      btnRefreshDashboard.disabled = true;
      const svg = btnRefreshDashboard.querySelector("svg");
      if (svg) svg.style.animation = "spin 0.8s linear infinite";
      showToast("Refreshing enterprise telemetry & traffic metrics...", "info");
      await loadStatus();
      await loadPorts();
      setTimeout(() => {
        if (svg) svg.style.animation = "";
        btnRefreshDashboard.disabled = false;
        showToast("Dashboard metrics up to date.", "success");
      }, 600);
    });
  }

  // ----------------------------------------------------------------------------
  // Initialization
  // ----------------------------------------------------------------------------
  const initialTab = window.location.hash || "#dashboard";
  switchTab(initialTab);
  loadStatus();
  loadPorts();

  // Poll status every 5 seconds
  setInterval(loadStatus, 5000);
});
