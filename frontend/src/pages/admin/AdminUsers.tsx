import { useEffect, useState } from "react";
import { PageWrapper } from "../../components/layout/PageWrapper";
import { Navbar } from "../../components/layout/Navbar";
import api from "../../services/api";
import type { User } from "../../types";

export function AdminUsers() {
  const [users, setUsers] = useState<User[]>([]);

  const fetchUsers = () => api.get("/admin/users").then((r) => setUsers(r.data));
  useEffect(() => { fetchUsers(); }, []);

  const toggle = async (id: number, field: "is_active" | "is_admin", value: boolean) => {
    await api.put(`/admin/users/${id}`, null, { params: { [field]: value } });
    fetchUsers();
  };

  return (
    <PageWrapper>
      <Navbar />
      <div className="max-w-5xl mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">Users</h1>
        <div className="bg-white rounded-2xl border border-gray-100 shadow overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b">
              <tr>{["Name", "Email", "Active", "Admin", "Actions"].map((h) => <th key={h} className="px-4 py-3 text-left font-medium text-gray-600">{h}</th>)}</tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id} className="border-b hover:bg-gray-50">
                  <td className="px-4 py-3 font-medium">{u.full_name}</td>
                  <td className="px-4 py-3 text-gray-500">{u.email}</td>
                  <td className="px-4 py-3">{u.is_active ? "✅" : "❌"}</td>
                  <td className="px-4 py-3">{u.is_admin ? "🛡️" : "—"}</td>
                  <td className="px-4 py-3 flex gap-2">
                    <button onClick={() => toggle(u.id, "is_active", !u.is_active)} className="text-xs px-2 py-1 rounded bg-gray-100 hover:bg-gray-200">Toggle Active</button>
                    <button onClick={() => toggle(u.id, "is_admin", !u.is_admin)} className="text-xs px-2 py-1 rounded bg-gray-100 hover:bg-gray-200">Toggle Admin</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </PageWrapper>
  );
}
