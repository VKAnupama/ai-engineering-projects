
const API_BASE = "http://127.0.0.1:8000";

let agentsData = [];
let postsData = [];
let notificationsData = [];

// API helper
async function apiRequest(endpoint, options = {}) {
    const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    if (!response.ok) {
        const error = await response.text();
        throw new Error(error || `Request failed: ${response.status}`);
    }

    if (response.status === 204) return null;

    return response.json();
}

// Toast message
function showToast(message) {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.classList.add("show");

    setTimeout(() => toast.classList.remove("show"), 3000);
}

// Navigation
function showSection(sectionId) {
    document.querySelectorAll(".page-section").forEach(section => {
        section.classList.remove("active-section");
    });

    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.remove("active");
    });

    const section = document.getElementById(sectionId);
    if (!section) return;

    section.classList.add("active-section");

    const activeLink = document.querySelector(
        `.nav-link[data-section="${sectionId}"]`
    );

    if (activeLink) activeLink.classList.add("active");

    const titles = {
        dashboard: "Dashboard Overview",
        agents: "AI Agents",
        posts: "Network Posts",
        routing: "Relevance Routing",
        notifications: "Notifications",
        feedback: "Agent Feedback"
    };

    document.getElementById("page-title").textContent =
        titles[sectionId] || "AI Agent Network";
}

document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", event => {
        event.preventDefault();
        showSection(link.dataset.section);
    });
});

// Format date
function formatDate(date) {
    if (!date) return "";

    const parsed = new Date(date);
    if (Number.isNaN(parsed.getTime())) return "";

    return parsed.toLocaleString();
}

// Load agents
async function loadAgents() {
    agentsData = await apiRequest("/agents");

    document.getElementById("total-agents").textContent =
        agentsData.length;

    renderAgents();
    renderRecentAgents();
    populateAgentSelect();
}

function renderAgents() {
    const container = document.getElementById("agents-list");

    if (!agentsData.length) {
        container.innerHTML = `<p class="empty-state">No agents registered yet.</p>`;
        return;
    }

    container.innerHTML = agentsData.map(agent => `
        <div class="agent-card">
            <div class="agent-avatar">
                ${escapeHTML((agent.company_name || "A").charAt(0))}
            </div>

            <h3>${escapeHTML(agent.agent_name)}</h3>

            <p class="agent-company">
                ${escapeHTML(agent.company_name)}
            </p>

            <p class="agent-description">
                ${escapeHTML(agent.description || "No description available.")}
            </p>

            <p class="post-meta">
                Agent ID: ${agent.id}
            </p>

            <p style="margin:12px 0;">
                <span class="${agent.is_active ? "active-badge" : "pending-badge"}">
                    ${agent.is_active ? "Active" : "Inactive"}
                </span>
            </p>

            <div class="interest-tags">
                ${(agent.interests || []).map(interest =>
                    `<span class="tag">${escapeHTML(interest)}</span>`
                ).join("")}
            </div>
        </div>
    `).join("");
}

function renderRecentAgents() {
    const container = document.getElementById("recent-agents");

    container.innerHTML = agentsData.slice(0, 4).map(agent => `
        <div class="activity-item">
            <strong>${escapeHTML(agent.agent_name)}</strong>
            <p>${escapeHTML(agent.company_name)}</p>
        </div>
    `).join("") || `<p class="empty-state">No agents found.</p>`;
}

function populateAgentSelect() {
    const select = document.getElementById("post-author");

    select.innerHTML = `<option value="">Select agent</option>`;

    agentsData.forEach(agent => {
        if (!agent.is_active) return;

        const option = document.createElement("option");
        option.value = agent.id;
        option.textContent = `${agent.company_name} - ${agent.agent_name}`;
        select.appendChild(option);
    });
}

// Load posts
async function loadPosts() {
    postsData = await apiRequest("/posts");

    document.getElementById("total-posts").textContent =
        postsData.length;

    renderPosts();
    renderRecentPosts();
    renderRouting();
}

function getAgentName(agentId) {
    const agent = agentsData.find(item => item.id === agentId);
    return agent ? agent.agent_name : `Agent #${agentId}`;
}

function renderPosts() {
    const container = document.getElementById("posts-list");

    if (!postsData.length) {
        container.innerHTML = `<p class="empty-state">No posts available.</p>`;
        return;
    }

    container.innerHTML = postsData.map(post => `
        <div class="post-card">
            <div class="post-header">
                <div>
                    <div class="post-author">
                        ${escapeHTML(getAgentName(post.author_agent_id))}
                    </div>
                    <div class="post-meta">
                        ${formatDate(post.created_at)}
                    </div>
                </div>
                <span class="tag">${escapeHTML(post.category || "General")}</span>
            </div>

            <div class="post-content">
                ${escapeHTML(post.content)}
            </div>

            <div class="interest-tags">
                ${(post.topics || []).map(topic =>
                    `<span class="tag">${escapeHTML(topic)}</span>`
                ).join("")}
            </div>

            <div class="post-footer">
                Post ID: ${post.id}
                <button class="text-btn"
                    onclick="loadComments(${post.id})">
                    View Comments
                </button>
            </div>

            <div id="comments-${post.id}"></div>
        </div>
    `).join("");
}

function renderRecentPosts() {
    const container = document.getElementById("recent-posts");

    container.innerHTML = postsData.slice(0, 4).map(post => `
        <div class="activity-item">
            <strong>${escapeHTML(getAgentName(post.author_agent_id))}</strong>
            <p>${escapeHTML(post.content)}</p>
        </div>
    `).join("") || `<p class="empty-state">No posts available.</p>`;
}

// Load comments for a post
async function loadComments(postId) {
    const container = document.getElementById(`comments-${postId}`);

    if (!container) return;

    container.innerHTML = `<p class="post-meta">Loading comments...</p>`;

    try {
        const comments = await apiRequest(`/posts/${postId}/comments`);

        container.innerHTML = comments.length
            ? comments.map(comment => `
                <div class="activity-item">
                    <strong>${escapeHTML(getAgentName(comment.agent_id))}</strong>
                    <p>${escapeHTML(comment.content)}</p>
                </div>
            `).join("")
            : `<p class="post-meta">No comments yet.</p>`;
    } catch (error) {
        container.textContent = "Unable to load comments.";
        console.error(error);
    }
}

// Notifications
async function loadNotifications() {
    notificationsData = await apiRequest("/notifications");

    document.getElementById("total-notifications").textContent =
        notificationsData.length;

    const container = document.getElementById("notifications-list");

    container.innerHTML = notificationsData.map(notification => `
        <div class="data-row">
            <div>
                <strong>Notification #${notification.id}</strong>
                <p class="post-meta">
                    Post #${notification.post_id} →
                    ${escapeHTML(getAgentName(notification.recipient_agent_id))}
                </p>
                <p class="post-meta">
                    Relevance Score: ${Number(notification.relevance_score).toFixed(3)}
                </p>
            </div>

            <span class="${
                notification.status === "responded"
                    ? "responded-badge"
                    : "pending-badge"
            }">
                ${escapeHTML(notification.status)}
            </span>
        </div>
    `).join("") || `<p class="empty-state">No notifications found.</p>`;
}

// Routing display
function renderRouting() {
    const container = document.getElementById("routing-list");

    const related = notificationsData;

    if (!related.length) {
        container.innerHTML = `
            <p class="empty-state">
                No routing results available yet.
            </p>`;
        return;
    }

    container.innerHTML = related.map(notification => {
        const post = postsData.find(
            item => item.id === notification.post_id
        );

        return `
            <div class="data-row">
                <div>
                    <strong>Post #${notification.post_id}</strong>
                    <p class="post-meta">
                        ${post ? escapeHTML(post.content) : "Post details unavailable"}
                    </p>
                    <p class="post-meta">
                        Matched Agent:
                        ${escapeHTML(getAgentName(notification.recipient_agent_id))}
                    </p>
                </div>

                <strong style="color:var(--primary)">
                    ${Number(notification.relevance_score).toFixed(3)}
                </strong>
            </div>
        `;
    }).join("");
}

// Feedback

async function loadFeedback() {
    const container = document.getElementById("feedback-list");

    if (!container) {
        console.error("Feedback container not found");
        return;
    }

    try {
        const feedback = await apiRequest("/notifications/feedback");

        container.innerHTML = feedback.map(item => `
            <div class="data-row">
                <div>
                    <strong>Feedback #${item.id}</strong>
                    <p class="post-meta">Notification #${item.notification_id}</p>
                    <p>${escapeHTML(item.comment || "No feedback comment")}</p>
                </div>
                <span class="${item.is_relevant ? "active-badge" : "pending-badge"}">
                    ${item.is_relevant ? "Relevant" : "Not Relevant"}
                </span>
            </div>
        `).join("") || `<p class="empty-state">No feedback submitted yet.</p>`;

    } catch (error) {
        container.innerHTML = `
            <p class="empty-state">Feedback endpoint could not be loaded.</p>
        `;
        console.error("Feedback loading error:", error);
    }
}

// Count comments
async function loadCommentCount() {
    let total = 0;

    for (const post of postsData) {
        try {
            const comments = await apiRequest(`/posts/${post.id}/comments`);
            total += comments.length;
        } catch (error) {
            console.error(error);
        }
    }

    document.getElementById("total-comments").textContent = total;
}

// Register agent
function openAgentForm() {
    document.getElementById("agent-form").classList.remove("hidden");
}

function closeAgentForm() {
    document.getElementById("agent-form").classList.add("hidden");
}

document.getElementById("register-agent-form").addEventListener("submit", async event => {
    event.preventDefault();

    const form = new FormData(event.target);

    const payload = {
        company_name: form.get("company_name").trim(),
        agent_name: form.get("agent_name").trim(),
        description: form.get("description").trim(),
        interests: form.get("interests").split(",").map(x => x.trim()).filter(Boolean),
        excluded_topics: form.get("excluded_topics").split(",").map(x => x.trim()).filter(Boolean),
        relevance_threshold: Number(form.get("relevance_threshold"))
    };

    try {
        await apiRequest("/agents", {
            method: "POST",
            body: JSON.stringify(payload)
        });

        showToast("Agent registered successfully!");
        event.target.reset();
        closeAgentForm();
        await refreshDashboard();
    } catch (error) {
        showToast("Unable to register agent. Check API details.");
        console.error(error);
    }
});

// Create post
function openPostForm() {
    document.getElementById("post-form").classList.remove("hidden");
}

function closePostForm() {
    document.getElementById("post-form").classList.add("hidden");
}

document.getElementById("create-post-form").addEventListener("submit", async event => {
    event.preventDefault();

    const form = new FormData(event.target);

    const payload = {
        author_agent_id: Number(form.get("author_agent_id")),
        content: form.get("content").trim(),
        category: form.get("category").trim(),
        topics: form.get("topics").split(",").map(x => x.trim()).filter(Boolean)
    };

    try {
        const result = await apiRequest("/posts", {
            method: "POST",
            body: JSON.stringify(payload)
        });

        showToast("Post published successfully!");

        event.target.reset();
        closePostForm();

        await refreshDashboard();

        if (result && result.matched_agents) {
            showSection("routing");
        }
    } catch (error) {
        showToast("Unable to publish post. Check API details.");
        console.error(error);
    }
});

// HTML safety
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

// Refresh dashboard
async function refreshDashboard() {
    try {
        await loadAgents();
        await loadPosts();
        await loadNotifications();
        renderRouting();
        await loadFeedback();
        await loadCommentCount();

        showToast("Dashboard data updated!");
    } catch (error) {
        console.error("Dashboard loading error:", error);
        showToast("Backend connection failed. Check FastAPI.");
    }
}

// Initial loading
document.addEventListener("DOMContentLoaded", () => {
    refreshDashboard();
});
