import React, { useEffect } from "react";
import { List, Button, Typography, Popconfirm, Tag, Dropdown, Divider } from "antd";
import { useNavigate } from "react-router-dom";
import { useSelector, useDispatch } from "react-redux";
import {
  fetchNotifications,
  markAsRead,
  markAsUnread,
  removeNotification,
} from "../../store/slices/notificationSlice";
import Loading from "../../components/Loading";

const { Title, Text } = Typography;

function Notifications() {
  const notifications = useSelector((state) => state.notifications.list);
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const loading = useSelector((state) => state.notifications.loading);

  // Lấy danh sách khi mount
  useEffect(() => {
    dispatch(fetchNotifications());
  }, [dispatch]);

  // Handlers
  const handleMarkAsRead = (id) => dispatch(markAsRead(id));
  const handleMarkAsUnread = (id) => dispatch(markAsUnread(id));
  const handleDelete = (id) => dispatch(removeNotification(id));

  const handleClick = async (notif) => {
    if (notif.status === "unread") {
      await dispatch(markAsRead(notif._id));
    }

    navigate("/chat-history-chatbot", {
      state: {
        scrollToId: notif.conversationId,
        scrollToMessageText: notif.messageText,
      },
    });
  };

  return (
    <>
      <Title level={3}>Thông báo</Title>
      <Divider />
      <Loading loading={loading}>
        <List
          itemLayout="horizontal"
          dataSource={notifications}
          locale={{ emptyText: "Không có thông báo nào." }}
          renderItem={(notif, index) => (
            <Dropdown
              trigger={["contextMenu"]}
              menu={{
                items: [
                  { key: "read", label: "Đánh dấu đã đọc", onClick: () => handleMarkAsRead(notif._id) },
                  { key: "unread", label: "Đánh dấu chưa đọc", onClick: () => handleMarkAsUnread(notif._id) },
                  { key: "delete", label: "Xóa", onClick: () => handleDelete(notif._id) },
                ],
              }}
            >
              <List.Item
                key={notif._id}
                onClick={() => handleClick(notif)}
                style={{
                  cursor: "pointer",
                  background: notif.status === "unread" ? "#fdf8eeff" : "white",
                  borderRadius: 6,
                  marginBottom: 8,
                  padding: "12px",
                }}
                actions={[
                  notif.status === "unread" ? (
                    <Button
                      key="mark-read"
                      size="small"
                      type="link"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleMarkAsRead(notif._id);
                      }}
                    >
                      Đánh dấu đã đọc
                    </Button>
                  ) : (
                    <Button
                      key="mark-unread"
                      size="small"
                      type="link"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleMarkAsUnread(notif._id);
                      }}
                    >
                      Đánh dấu chưa đọc
                    </Button>
                  ),
                  <Popconfirm
                    key="delete"
                    title="Xóa thông báo này?"
                    onConfirm={(e) => {
                      e?.stopPropagation(); // ✅ chặn click khi confirm
                      handleDelete(notif._id);
                    }}
                    onCancel={(e) => e?.stopPropagation()} // ✅ chặn khi ấn "Hủy"
                    okText="Xóa"
                    cancelText="Hủy"
                  >
                    <Button
                      size="small"
                      danger
                      onClick={(e) => e.stopPropagation()} // ✅ chặn click khi mở popconfirm
                    >
                      Xóa
                    </Button>
                  </Popconfirm>
                ]}
              >
              <List.Item.Meta
                title={
                  <span>
                    <Text strong>
                      {index + 1}. {notif.message}
                    </Text>{" "}
                    {notif.status === "unread" && <Tag color="red">Mới</Tag>}
                  </span>
                }
                description={
                  <Text type="secondary">
                    {notif.time
                      ? new Date(notif.time).toLocaleString("vi-VN", { timeZone: "Asia/Ho_Chi_Minh" })
                      : "Không rõ thời gian"}
                  </Text>
                }
              />
              </List.Item>
            </Dropdown>
          )}
        />
      </Loading>
    </>
  );
}

export default Notifications;
