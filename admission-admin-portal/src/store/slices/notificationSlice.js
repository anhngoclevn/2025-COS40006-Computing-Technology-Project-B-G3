import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import {
  getNotifications,
  markNotificationRead,
  markNotificationUnread,
  deleteNotification,
} from "../../pages/Notification/services";

// ---- Async actions ----
export const fetchNotifications = createAsyncThunk(
  "notifications/fetchAll",
  async () => {
    const res = await getNotifications();
    return res.data;
  }
);

export const markAsRead = createAsyncThunk(
  "notifications/markAsRead",
  async (id) => {
    await markNotificationRead(id);
    return id;
  }
);

export const markAsUnread = createAsyncThunk(
  "notifications/markAsUnread",
  async (id) => {
    await markNotificationUnread(id);
    return id;
  }
);

export const removeNotification = createAsyncThunk(
  "notifications/remove",
  async (id) => {
    await deleteNotification(id);
    return id;
  }
);

// ---- Slice ----
const notificationSlice = createSlice({
  name: "notifications",
  initialState: {
    list: [],
    loading: false,
    error: null,
  },
  reducers: {
    setNotifications(state, action) {
      state.list = action.payload.sort(
        (a, b) => new Date(b.time) - new Date(a.time)
      );
    },
  },
  extraReducers: (builder) => {
    builder
      // ===== Khi bắt đầu fetch =====
      .addCase(fetchNotifications.pending, (state) => {
        state.loading = true;       // bật loading
        state.error = null;         // reset lỗi
      })

      // ===== Khi fetch thành công =====
      .addCase(fetchNotifications.fulfilled, (state, action) => {
        state.loading = false;      // tắt loading
        state.list = (action.payload || []).sort(
          (a, b) => new Date(b.time) - new Date(a.time)
        );
      })

      // ===== Khi fetch thất bại =====
      .addCase(fetchNotifications.rejected, (state, action) => {
        state.loading = false;      // tắt loading
        state.error = action.error?.message || "Không thể tải danh sách thông báo";
      })

      // ===== Đánh dấu đã đọc =====
      .addCase(markAsRead.fulfilled, (state, action) => {
        state.list = state.list.map((n) =>
          n._id === action.payload ? { ...n, status: "read" } : n
        );
      })

      // ===== Đánh dấu chưa đọc =====
      .addCase(markAsUnread.fulfilled, (state, action) => {
        state.list = state.list.map((n) =>
          n._id === action.payload ? { ...n, status: "unread" } : n
        );
      })

      // ===== Xóa thông báo =====
      .addCase(removeNotification.fulfilled, (state, action) => {
        state.list = state.list.filter((n) => n._id !== action.payload);
      });
  },
});

export const { setNotifications } = notificationSlice.actions;
export default notificationSlice.reducer;
