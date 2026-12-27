import { NavLink, Outlet, useLocation } from "react-router-dom";
import { Activity, Building2, ChartNoAxesCombined, ClipboardList, Home, Menu, Users, Wifi, X } from "lucide-react";
import { useState } from "react";

const nav = [
  { to: "/dashboard", label: "Overview", icon: Home },
  { to: "/enquiries", label: "Enquiries", icon: ClipboardList },
  { to: "/ai-review", label: "AI review", icon: Activity },
  { to: "/customers", label: "Customers", icon: Users },
  { to: "/analytics", label: "Analytics", icon: ChartNoAxesCombined },
];

export default function Shell() {
  const [open, setOpen] = useState(false);
  const location = useLocation();
  const page = nav.find((item) => location.pathname.startsWith(item.to))?.label ?? "Workspace";

  return (
    <div className="app-shell">
      {open && <button className="mobile-scrim" aria-label="Close navigation" onClick={() => setOpen(false)} />}
      <aside className={`sidebar ${open ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-mark"><Building2 size={21} /></div>
          <div><strong>EstateFlow<span>AI</span></strong><small>PROPERTY WORKSPACE</small></div>
          <button className="icon-button mobile-close" onClick={() => setOpen(false)} aria-label="Close menu"><X size={18}/></button>
        </div>
        <div className="workspace-label">WORKSPACE</div>
        <nav className="nav-list">
          {nav.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} onClick={() => setOpen(false)} className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
              <Icon size={18} strokeWidth={1.8}/><span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="help-card">
            <div className="help-icon"><Activity size={17}/></div>
            <strong>Human-led AI</strong>
            <p>AI assists your team. Your team makes the decisions.</p>
          </div>
          <div className="sidebar-foot">ESTATEFLOW AI · MVP 0.1</div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <button className="icon-button menu-trigger" onClick={() => setOpen(true)} aria-label="Open navigation"><Menu size={20}/></button>
          <div className="breadcrumb"><span>Workspace</span><b>/</b><strong>{page}</strong></div>
          <div className="topbar-right">
            <div className="connection"><Wifi size={15}/><span>API connection configured</span></div>
            <div className="avatar">EA</div>
            <div className="profile"><strong>Estate Agent</strong><small>Demo workspace</small></div>
          </div>
        </header>
        <div className="page-container"><Outlet /></div>
        <footer className="app-footer"><span>EstateFlow AI</span><span>AI-assisted property enquiry management · Human oversight built in</span></footer>
      </main>
    </div>
  );
}
