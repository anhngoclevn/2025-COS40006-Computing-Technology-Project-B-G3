import { Outlet } from "react-router-dom";
import { Layout } from "antd";
import landingImg from "../../assets/landing.jpg";
import "./index.css";

const { Header, Content, Footer } = Layout;

export default function AuthLayout() {
  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Header style={{ display: "flex", alignItems: "center" }}>
        <div className="logo" style={{ marginRight: "24px" }}>
          <img src="/logo.png" alt="Logo" style={{ height: 40 }} />
        </div>
      </Header>
      <Content
        style={{
          display: "flex",
          flexDirection: "row",
          background: "#f0f2f5",
        }}
      >
        {/* Cột trái: ẩn khi mobile */}
        <div
          className="auth-image-container"
          style={{
            flex: 1,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            position: "relative",
            overflow: "hidden",
          }}
        >
          <img
            src={landingImg}
            alt="Landing"
            className="auth-image"
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              filter: "brightness(0.85)", // Mờ nhẹ
            }}
          />
        </div>

        {/* Cột phải: form */}
        <div
          style={{
            flex: 1,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            padding: "48px 16px",
            background: "#ffffff",
          }}
        >
          <div style={{ maxWidth: 400, width: "100%" }}>
            <Outlet />
          </div>
        </div>
      </Content>

      <Footer style={{ textAlign: "center", background: "#f0f2f5" }}>Swinburne Admission Chatbot Portal ©2025 - Nguyen Phuc</Footer>
    </Layout>
  );
}
