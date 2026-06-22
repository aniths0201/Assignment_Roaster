import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { useAuth } from "../../context/AuthContext";
import { Flame } from "lucide-react";

export function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <nav className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-100 shadow-sm">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 font-bold text-xl text-orange-600">
          <Flame className="w-6 h-6" />
          Assignment_Roaster
        </Link>
        <div className="flex items-center gap-4">
          <Link to="/leaderboard" className="text-gray-600 hover:text-orange-600 transition-colors text-sm font-medium">
            Leaderboard
          </Link>
          {user ? (
            <>
              <Link to="/dashboard" className="text-gray-600 hover:text-orange-600 transition-colors text-sm font-medium">
                Dashboard
              </Link>
              {user.is_admin && (
                <Link to="/admin" className="text-gray-600 hover:text-orange-600 transition-colors text-sm font-medium">
                  Admin
                </Link>
              )}
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleLogout}
                className="text-sm text-gray-500 hover:text-red-500 transition-colors"
              >
                Logout
              </motion.button>
            </>
          ) : (
            <Link to="/login">
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                className="px-4 py-2 rounded-full bg-orange-500 text-white text-sm font-semibold hover:bg-orange-600 transition-colors"
              >
                Sign In
              </motion.button>
            </Link>
          )}
        </div>
      </div>
    </nav>
  );
}
