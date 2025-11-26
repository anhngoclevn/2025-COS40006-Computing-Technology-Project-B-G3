import React, { useState } from "react";
import ReactMarkdown from "react-markdown";
import { Card, Typography, Dropdown, Menu, Modal } from "antd";
import { EllipsisOutlined } from "@ant-design/icons";

const { Text } = Typography;

export default function ConversationDetail({
  conv,
  scrollToId,
  scrollToMessageText,
  messageRefs,
  onShowInfo,      
  onDeleteConv     
}) {
  const [confirmVisible, setConfirmVisible] = useState(false);

  if (!conv) return <div>Không tìm thấy hội thoại.</div>;

  const menu = (
    <Menu>
      <Menu.Item key="info" onClick={() => onShowInfo(conv)}>
        Thông tin học sinh
      </Menu.Item>
      <Menu.Item key="delete" onClick={() => setConfirmVisible(true)}>
        Xóa hội thoại
      </Menu.Item>
    </Menu>
  );

  const handleDelete = () => {
    onDeleteConv(conv._id);
    setConfirmVisible(false);
  };

  return (
  <>
    <Card
      style={{ borderRadius: 8 }}
      title={
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "flex", flexDirection: "column" }}>
            <Text strong>{conv.user?.name || "Người dùng ẩn danh"}</Text>
            <Text type="secondary" style={{ fontSize: 12 }}>
              {conv.timestamp ? new Date(conv.timestamp).toLocaleString() : ""}
            </Text>
          </div>
          <Dropdown overlay={menu} trigger={['click']}>
            <EllipsisOutlined style={{ fontSize: 20, cursor: "pointer" }} />
          </Dropdown>
        </div>
      }
    >
      <div
        style={{
          maxHeight: "60vh",
          overflowY: "auto",
          padding: 16,
          display: "flex",
          flexDirection: "column",
          gap: 6,
          background: "#fff",
        }}
      >
        {conv.messages.length === 0 ? (
          <Text type="secondary">Chưa có tin nhắn nào.</Text>
        ) : (
          conv.messages.map((msg, idx) => {
            const isTarget =
              conv._id === scrollToId &&
              msg.text?.includes(scrollToMessageText);

            const isUser = msg.role === "user";

            return (
              <div
                key={idx}
                ref={isTarget ? (el) => (messageRefs.current[`${conv._id}-${idx}`] = el) : null}
                style={{
                  padding: "10px 14px",
                  borderRadius: "8px",
                  maxWidth: "70%",
                  alignSelf: isUser ? "flex-start" : "flex-end",
                  backgroundColor: isTarget
                    ? "#ffe7ba"
                    : isUser
                    ? "#ffffff"
                    : "#e6f7ff",
                  boxShadow: "0 1px 2px rgba(0,0,0,0.1)",
                }}
              >
                <ReactMarkdown>{msg.text}</ReactMarkdown>
              </div>
            );
          })
        )}
      </div>
    </Card>
    <Modal
      title="Xác nhận xóa hội thoại"
      open={confirmVisible}
      onOk={handleDelete}
      onCancel={() => setConfirmVisible(false)}
      okText="Xóa"
      cancelText="Hủy"
      okButtonProps={{ danger: true }}
    >
      Bạn có chắc muốn xóa hội thoại này không?
    </Modal>
  </>
);

}
