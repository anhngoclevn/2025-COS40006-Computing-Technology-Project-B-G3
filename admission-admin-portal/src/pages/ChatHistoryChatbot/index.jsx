import React, { useEffect, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { Layout, Typography, Divider, message } from "antd";
import { getConversations, deleteConversation } from "./services.js";
import ConversationList from "./List.jsx";
import ConversationDetail from "./Detail.jsx";
import UserInfoModal from "./UserInfoModal.jsx";

const { Sider, Content } = Layout;
const { Title } = Typography;

export default function ChatHistoryChatbot() {
  const location = useLocation();
  const { scrollToId, scrollToMessageText } = location.state || {};

  const [conversations, setConversations] = useState([]);
  const [selectedId, setSelectedId] = useState(scrollToId || null);
  const [infoOpen, setInfoOpen] = useState(false);
  const [selectedConv, setSelectedConv] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(5);
  const messageRefs = useRef({});

  // 🟢 Lấy danh sách hội thoại
  useEffect(() => {
    getConversations()
      .then((res) => setConversations(res.data))
      .catch((err) => console.error("Error fetching conversations:", err));
  }, []);

  // pagination
  const handlePageChange = (page, size) => {
    setCurrentPage(page);
    setPageSize(size);
  };

  // 🟢 Scroll đến hội thoại cụ thể (nếu có)
  useEffect(() => {
    if (scrollToId && conversations.length) {
      setSelectedId(scrollToId);
      const convIndex = conversations.findIndex((c) => c._id === scrollToId);
      if (convIndex !== -1) setCurrentPage(Math.floor(convIndex / pageSize) + 1);
    }
  }, [scrollToId, conversations, pageSize]);

  // 🟢 Hàm xóa hội thoại
  const handleDeleteConversation = async (id) => {
    try {
      await deleteConversation(id);
      setConversations((prev) => prev.filter((c) => c._id !== id));
      if (selectedId === id) setSelectedId(null);
      message.success("Đã xóa hội thoại");
    } catch (err) {
      console.error("Error deleting conversation:", err);
      message.error("Lỗi khi xóa hội thoại");
    }
  };

  // 🟢 Khi nhấn “Thông tin học sinh”
  const handleShowInfo = (conv) => {
    setSelectedConv(conv);
    setInfoOpen(true);
  };

  const selectedConversation = conversations.find((c) => c._id === selectedId);

  return (
    <>
      <Title level={3}>Lịch sử trò chuyện với chatbot tư vấn</Title>
      <Divider />
      <Layout>
        <Sider
          width={340}
          theme="light"
          style={{
            display: "flex",
            flexDirection: "column",
            background: "#fff",
          }}
        >
          <ConversationList
            conversations={conversations}
            selectedId={selectedId}
            onSelect={setSelectedId}
            onShowInfo={handleShowInfo}
            onDelete={handleDeleteConversation}
            currentPage={currentPage}
            pageSize={pageSize}
            onPageChange={handlePageChange}
          />
        </Sider>

        <Content
          style={{
            overflowY: "auto",
            background: "#fff",
            paddingLeft: "16px",
          }}
        >
          {selectedId ? (
            <ConversationDetail
              conv={selectedConversation}
              scrollToId={scrollToId}
              scrollToMessageText={scrollToMessageText}
              messageRefs={messageRefs}
              onShowInfo={handleShowInfo}
              onDeleteConv={handleDeleteConversation}
            />
          ) : (
            <div
              style={{
                color: "#999",
                background: "white",
                padding: 20,
                borderRadius: 8,
              }}
            >
              Hãy chọn một hội thoại bên trái để xem chi tiết
            </div>
          )}
        </Content>
      </Layout>

      <UserInfoModal
        open={infoOpen}
        onClose={() => setInfoOpen(false)}
        user={selectedConv?.user}
      />
    </>
  );
}
