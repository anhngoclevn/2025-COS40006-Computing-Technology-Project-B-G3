import React from "react";
import { List, Pagination } from "antd";

export default function ConversationList({
  conversations,
  selectedId,
  onSelect,
  currentPage,
  pageSize,
  onPageChange,
}) {
  // Slice data cho trang hiện tại
  const paginatedData = [...conversations]
    .reverse()
    .slice((currentPage - 1) * pageSize, currentPage * pageSize);

  return (
    <>
      <List
        itemLayout="vertical"
        dataSource={paginatedData}
        locale={{ emptyText: "Không có hội thoại." }}
        renderItem={(conv) => (
          <List.Item
            onClick={() => onSelect(conv._id)}
            style={{
              cursor: "pointer",
              backgroundColor: selectedId === conv._id ? "#f0f5ff" : "white",
              padding: "12px",
              borderBottom: "1px solid #f0f0f0",
            }}
          >
            <div style={{ fontWeight: "500" }}>
              {conv.user?.name || "Ẩn danh"}
            </div>
            <div style={{ fontSize: "12px", color: "#666" }}>
              {conv.timestamp ? new Date(conv.timestamp).toLocaleString() : ""}
            </div>
            <div style={{ fontSize: "12px", color: "#999" }}>
              {conv.messages?.[0]?.text?.slice(0, 40) || ""}
            </div>
          </List.Item>
        )}
      />

      <Pagination
        current={currentPage}
        pageSize={pageSize}
        total={conversations.length}
        onChange={(page, size) => onPageChange(page, size)} // page hoặc pageSize thay đổi
        showSizeChanger
        pageSizeOptions={["5", "10", "20", "50"]}
        size="small"
        style={{ marginTop: 12, textAlign: "center" }}
      />
    </>
  );
}
