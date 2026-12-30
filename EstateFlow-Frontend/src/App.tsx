import { Navigate, Route, Routes } from "react-router-dom";
import Shell from "./components/Shell";
import ProtectedRoute from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";

import Dashboard from "./pages/Dashboard";
import Enquiries from "./pages/Enquiries";
import NewEnquiry from "./pages/NewEnquiry";
import EnquiryDetail from "./pages/EnquiryDetail";
import AIReview from "./pages/AIReview";
import Customers from "./pages/Customers";
import Analytics from "./pages/Analytics";
import Settings from "./pages/Settings";
import PublicEnquiry from "./pages/PublicEnquiry";
import Login from "./pages/Login";

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        {/* Public customer enquiry page */}
        <Route path="/" element={<PublicEnquiry />} />

        {/* Staff login */}
        <Route path="/login" element={<Login />} />

        {/* Protected staff application */}
        <Route element={<ProtectedRoute />}>
          <Route element={<Shell />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/enquiries" element={<Enquiries />} />
            <Route path="/enquiries/new" element={<NewEnquiry />} />
            <Route path="/enquiries/:id" element={<EnquiryDetail />} />
            <Route path="/ai-review" element={<AIReview />} />
            <Route path="/customers" element={<Customers />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/settings" element={<Settings />} />
          </Route>
        </Route>

        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </AuthProvider>
  );
}