import { useEffect, useState } from "react";
import { useRouter } from "next/router";

export default function ProtectedRoute({
  children,
  role,
}: {
  children: React.ReactNode;
  role?: "admin" | "user";
}) {
  const router = useRouter();
  const [authorized, setAuthorized] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem("token");
    const userRole = localStorage.getItem("role");

    if (!token) {
      router.push("/login");
    } else if (role && userRole !== role) {
      router.push("/");
    } else {
      setAuthorized(true);
    }
  }, [router, role]);

  if (!authorized) return null;
  return <>{children}</>;
}
