import { Routes, Route } from "react-router-dom";
import AuthLayout from "../layouts/AuthLayout";
import MainLayout from "../layouts/MainLayout";

import Login from "../pages/Login";
import Home from "../pages/Dashboard";
import Notification from "../pages/Notification";
import AccountManagement from "../pages/AccountSetting";
import AccountPassword from "../pages/AccountPassword";

import UserManagement from "../pages/User";
import AdmissionDataManagement from "../pages/AdmissionDataManagement";
import ChatHistoryChatbot from "../pages/ChatHistoryChatbot";
import ChatHistoryConsultant from "../pages/ChatHistoryConsultant";

import PrivateRoute from "./PrivateRoute";
import GuestRoute from "./GuestRoute";

export default function AppRoutes() {
  return (
    <Routes>
      <Route
        element={
          <GuestRoute>
            <AuthLayout />
          </GuestRoute>
        }
      >
        <Route path="/login" element={<Login />} />
      </Route>

      <Route
        element={
          <PrivateRoute>
            <MainLayout />
          </PrivateRoute>
        }
      >
        <Route path="/" element={<Home />} />
        <Route path="/users" element={<UserManagement />} />
        <Route path="/admission-data" element={<AdmissionDataManagement />} />
        <Route path="/chat-history-chatbot" element={<ChatHistoryChatbot />} />
        <Route path="/chat-history-consultant" element={<ChatHistoryConsultant />} />
        <Route path="/notifications" element={<Notification />} />
        <Route path="/history" element={<History />} />
        <Route path="/account" element={<AccountManagement />} />
        <Route path="/account/change-password" element={<AccountPassword />} />
      </Route>
    </Routes>
  );
}
