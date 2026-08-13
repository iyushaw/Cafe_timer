using Vue.js, the design philosophy should shift from a legacy desktop application to a "unified experience" that is web-polished, responsive, and secure. This design reconciles the core business features of CafeSuite with the modern architectural patterns of LXD (for infrastructure management) and Velociraptor (for real-time monitoring and themes).
Design Approach for the New UI

    State-Driven Dashboard: Following the LXD model, the UI will provide a single-pane-of-glass dashboard that scales from a single location to a cluster across multiple data centers or branches.
    Real-Time Workstation Grid: The central feature will be an interactive grid representing the computers. Each node will display real-time status (CPU, RAM, Active User) and state (e.g., "Ready for Use," "Cleaning," or "Locked").
    Dark/Light Mode Integration: Incorporating Velociraptor-style UI customization, the system will support a global theme toggle to improve administrator comfort during long shifts.
    mTLS-Gated Access: The login screen will only be accessible after a successful Mutual TLS handshake, ensuring the Remote API is hardened against unauthorized access [5, Conversation History].
    Module-Based Navigation: The sidebar will reflect the core CafeSuite modules: Workstation Control, Customer Database, Product Sales (POS), and Detailed Reports/Statistics.

Prompt for Creating the UI and CSS
System Role: You are a Senior Frontend Engineer specialized in Vue.js 3, Vite, and Tailwind CSS. Your task is to build a modern, reactive administrative dashboard for a cyber cafe management suite.
The Task: Create a Vue 3 component suite for the Enterprise Endpoint Orchestrator (EEO).
1. Component Structure:

    MainLayout.vue: A layout featuring a collapsible sidebar for navigation (Overview, Clients, Inventory, Reports) and a top bar with a Dark/Light mode toggle and system status indicators.
    WorkstationGrid.vue: A reactive grid of workstation cards. Each card must show:
        Machine ID and Status Icon (Green for active, Gray for offline, Blue for "Instant Recovery" in progress).
        Progress bar for the current session's remaining time.
        Quick-action buttons: LOCK, UNLOCK, REBOOT [Conversation History].
    CustomerTable.vue: A searchable data table for the "customer database" using Tailwind-styled rows.
    POSSystem.vue: A clean interface for selling products with a cart and checkout button.

2. Styling & CSS Requirements (Tailwind):

    Theme: Implement a "Dark Mode" as the default, using a deep slate palette (#0f172a) and a "Light Mode" using soft grays.
    Animations: Use Vue transitions for the workstation status changes (e.g., a pulse effect when a machine is "Ready for Use").
    Responsiveness: Ensure the grid adapts from mobile view (list) to large desktop view (dense grid).

3. Specific UI Logic:

    Pre-Auth State: The UI should handle a "Waiting for Certificate" state to reflect the mTLS requirement.
    Real-time Updates: Use a mock reactive store (Pinia) to simulate incoming gRPC heartbeat data (CPU/RAM metrics) [Conversation History].

CSS Boilerplate to Include:

@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --cafe-green: #10b981; /* Status: Ready */
  --cafe-blue: #3b82f6;  /* Status: Recovery */
  --cafe-red: #ef4444;   /* Status: Locked/Alert */
}

.dark {
  background-color: #0f172a;
  color: #f8fafc;
}

.workstation-card {
  @apply p-4 rounded-xl border transition-all duration-300 hover:shadow-lg;
}

.status-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: .5; }
}
