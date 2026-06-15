import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ThemeProvider, createTheme, CssBaseline } from "@mui/material";
import Navbar from "./components/Navbar";
import Home from "./pages/Home";
import Catalog from "./pages/Catalog";
import ProductDetails from "./pages/ProductDetails";
import AISearch from "./pages/AISearch";
import AIChat from "./pages/AIChat";
import Dashboard from "./pages/Dashboard";

// Initialize TanStack React Query Client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: false
    }
  }
});

// Configure Material UI Dark Theme overrides to match index.css styling
const darkTheme = createTheme({
  palette: {
    mode: "dark",
    background: {
      default: "#0a0b10",
      paper: "rgba(18, 20, 32, 0.95)"
    },
    primary: {
      main: "#4facfe"
    },
    secondary: {
      main: "#00f2fe"
    },
    text: {
      primary: "#f5f6fa",
      secondary: "#a0aec0"
    }
  },
  typography: {
    fontFamily: "'Plus Jakarta Sans', 'Outfit', sans-serif"
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          textTransform: "none",
          borderRadius: "8px"
        }
      }
    },
    MuiCard: {
      styleOverrides: {
        root: {
          backgroundImage: "none",
          backgroundColor: "rgba(255, 255, 255, 0.02)"
        }
      }
    }
  }
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider theme={darkTheme}>
        <CssBaseline />
        <BrowserRouter>
          <BoxWrapper>
            <Navbar />
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/catalog" element={<Catalog />} />
              <Route path="/products/:id" element={<ProductDetails />} />
              <Route path="/search" element={<AISearch />} />
              <Route path="/chat" element={<AIChat />} />
              <Route path="/dashboard" element={<Dashboard />} />
            </Routes>
          </BoxWrapper>
        </BrowserRouter>
      </ThemeProvider>
    </QueryClientProvider>
  );
}

// Simple wrapper utility for responsive heights
function BoxWrapper({ children }) {
  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      {children}
    </div>
  );
}

export default App;
