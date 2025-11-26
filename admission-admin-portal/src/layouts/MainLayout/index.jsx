import { Layout, Menu, Avatar, Popover, Space, Card, message, Badge, Dropdown } from "antd";
import { Link, useLocation, Outlet, useNavigate } from "react-router-dom";
import { useSelector, useDispatch } from "react-redux";
import { logout } from "../../store/slices/authSlice";
import { 
  setNotifications, 
  markAsRead, 
  markAsUnread 
} from "../../store/slices/notificationSlice";
import { UserOutlined, LogoutOutlined, SettingOutlined, KeyOutlined, BellOutlined } from "@ant-design/icons";
import "./index.css";
import { logoutApi } from "./services";
import React, { useEffect } from "react";
import config from "../../config";

const { Header, Content, Footer } = Layout;

const menuItems = [
  { key: "1", path: "/", label: <Link to="/">Dashboard</Link> },
  { key: "2", path: "/users", label: <Link to="/users">Quản lý người dùng</Link> },
  { key: "3", path: "/admission-data", label: <Link to="/admission-data">Quản lý thông tin tuyển sinh</Link> },
  {
    key: "4",
    label: "Lịch sử trò chuyện",
    children: [
      { key: "4-1", path: "/chat-history-chatbot", label: <Link to="/chat-history-chatbot">Trò chuyện với chatbot</Link> },
      { key: "4-2", path: "/chat-history-consultant", label: <Link to="/chat-history-consultant">Trò chuyện với tư vấn viên</Link> },
    ],
  },
];

export default function MainLayout() {
  const location = useLocation();
  const navigate = useNavigate();
  const dispatch = useDispatch();

  const user = useSelector((state) => state.auth.user);
  const allNotifications = useSelector((state) => state.notifications.list);
  const notifications = allNotifications.slice(0, 3);

  // Fetch + SSE
  useEffect(() => {
    const evtSource = new EventSource(`${config.API_BASE_URL}/notifications/stream`);

    evtSource.onmessage = (event) => {
      const data = JSON.parse(event.data);
      dispatch(setNotifications(data));
    };

    return () => {
      evtSource.close();
    };
  }, [dispatch]);

  // Handlers
  const markAsReadHandler = (id) => dispatch(markAsRead(id));
  const markAsUnreadHandler = (id) => dispatch(markAsUnread(id));

  const normalizePath = (path) => {
    const guidRegex = /\/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$/;
    if (guidRegex.test(path)) return path.replace(guidRegex, "");
    const segments = path.split("/").filter(Boolean);
    if (segments.length <= 1) return path;
    segments.pop();
    return "/" + segments.join("/");
  };

  const findSelectedKey = (path) => {
    const normalizedPath = normalizePath(path);
    for (const item of menuItems) {
      if (item.children) {
        for (const child of item.children) {
          if (child.path && normalizedPath.startsWith(child.path)) {
            return child.key;
          }
        }
      }
    }
    for (const item of menuItems) {
      if (item.path && normalizedPath === item.path) {
        return item.key;
      }
    }
    return "";
  };

  const selectedKey = findSelectedKey(location.pathname);

  const handleLogout = async () => {
    try {
      await logoutApi();
      message.success("Đăng xuất thành công");
    } catch (err) {
      console.error("Logout failed:", err?.response?.data?.msg || err.message);
      message.error(err?.response?.data?.msg || "Đăng xuất thất bại");
    } finally {
      dispatch(logout());
      navigate("/login");
    }
  };

  const popoverContent = (
    <Card style={{ width: 240 }} bodyStyle={{ padding: 16 }} bordered>
      <div style={{ textAlign: "center", marginBottom: 12 }}>
        <Avatar size={64} icon={<UserOutlined />} src={user?.avatar} style={{ marginBottom: 8 }} />
        <div style={{ fontWeight: "bold" }}>{user?.first_name + " " + user?.last_name || "Người dùng"}</div>
      </div>
      <Menu
        selectable={false}
        style={{ border: "none" }}
        items={[
          { key: "account", icon: <SettingOutlined />, label: <Link to="/account">Quản lý tài khoản</Link> },
          { key: "change-password", icon: <KeyOutlined />, label: <Link to="/account/change-password">Đổi mật khẩu</Link> },
          { key: "logout", icon: <LogoutOutlined />, label: "Đăng xuất", onClick: handleLogout },
        ]}
      />
    </Card>
  );

  const notificationContent = (
    <Card
      style={{ width: 300 }}
      styles={{ body: { padding: 0 } }}
      variant="outlined"
      title="Thông báo"
      extra={<a href="/notifications">Xem tất cả</a>}
    >
      <Menu
        selectable={false}
        items={notifications.map((notif, index) => ({
          key: notif._id || index,
          label: (
            <Dropdown
              trigger={["contextMenu"]}
              menu={{
                items: [
                  { key: "mark-unread", label: "Đánh dấu chưa đọc", onClick: () => markAsUnreadHandler(notif._id) },
                ],
              }}
            >
              <div
                onContextMenu={(e) => e.preventDefault()}
                onClick={() => {
                  markAsReadHandler(notif._id);
                  navigate("/chat-history-chatbot", {
                    state: { scrollToId: notif.conversationId, scrollToMessageText: notif.messageText },
                  });
                }}
                style={{ cursor: "pointer", fontWeight: notif.status === "unread" ? "bold" : "normal" }}
              >
                <div>{notif.message}</div>
                <div style={{ fontSize: "12px", color: "#888" }}>
                  {notif.time ? new Date(notif.time).toLocaleString() : ""}
                </div>
              </div>
            </Dropdown>
          ),
        }))}
      />
    </Card>
  );

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Header style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ display: "flex", alignItems: "center" }}>
          <div className="logo" style={{ marginRight: "24px" }}>
            <img src="/logo.png" alt="Logo" style={{ height: 40 }} />
          </div>
          <Menu theme="dark" mode="horizontal" selectedKeys={[selectedKey]} items={menuItems} style={{ minWidth: 800 }} />
        </div>

        <div style={{ display: "flex", alignItems: "center" }}>
          <Space size={34} align="center">
            {/* Popover thông báo */}
            <Popover content={notificationContent} trigger="click" placement="bottomRight">
              <Space style={{ color: "#fff", cursor: "pointer", fontWeight: 500, display: "flex", alignItems: "center" }}>
                <Badge count={allNotifications.filter((n) => n.status === "unread").length} size="small" offset={[0, 0]}>
                  <BellOutlined style={{ color: "#fff", cursor: "pointer", fontSize: "20px" }} />
                </Badge>
              </Space>
            </Popover>

            {/* Popover user */}
            <Popover content={popoverContent} trigger="click" placement="bottomRight">
              <Space style={{ color: "#fff", cursor: "pointer", fontWeight: 500, display: "flex", alignItems: "center" }}>
                <UserOutlined style={{ color: "#fff", cursor: "pointer", fontSize: "20px" }} />
                <span>{user?.first_name + " " + user?.last_name || "User"}</span>
              </Space>
            </Popover>
          </Space>
        </div>
      </Header>

      <Content style={{ padding: "24px 50px", background: "#fff", flex: 1 }}>
        <Outlet />
      </Content>

      <Footer style={{ textAlign: "center" }}>
        Swinburne Admission Chatbot Portal ©2025 - Nguyen Phuc
      </Footer>
    </Layout>
  );
}
