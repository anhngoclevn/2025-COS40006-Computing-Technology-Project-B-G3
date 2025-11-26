import { useSelector } from "react-redux";
import { Navigate } from "react-router-dom";

export default function GuestRoute({ children }) {
  const accessToken = useSelector((state) => state.auth.accessToken);
  if (accessToken) {
    return <Navigate to="/" replace />;
  }
  return children;
}
