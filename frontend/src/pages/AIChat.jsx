import React, { useState, useRef, useEffect } from "react";
import axios from "axios";
import { Box, Typography, TextField, Button, Avatar, Paper, Divider, CircularProgress } from "@mui/material";
import SendIcon from "@mui/icons-material/Send";
import AutoAwesomeIcon from "@mui/icons-material/AutoAwesome";
import SmartToyIcon from "@mui/icons-material/SmartToy";
import PersonIcon from "@mui/icons-material/Person";
import ProductCard from "../components/ProductCard";

export default function AIChat() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: "Hello! I am Antigravity, your AI Music Instrument expert. Tell me about your musical interests, skill level, and budget, and I'll find the perfect gear for you!"
    }
  ]);
  const [inputText, setInputText] = useState("");
  const [loading, setLoading] = useState(false);
  const [recommendations, setRecommendations] = useState([]);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = (e) => {
    if (e) e.preventDefault();
    if (!inputText.trim() || loading) return;

    const userMsg = inputText.trim();
    setInputText("");
    setMessages(prev => [...prev, { role: "user", content: userMsg }]);
    setLoading(true);

    // Prepare history payload for API (exclude first introductory message if needed, or send all)
    const historyPayload = messages.map(m => ({
      role: m.role,
      content: m.content
    }));

    axios.post("http://localhost:8000/api/ai/chat", {
      message: userMsg,
      history: historyPayload
    })
      .then(res => {
        setMessages(prev => [...prev, { role: "assistant", content: res.data.reply }]);
        if (res.data.recommended_products && res.data.recommended_products.length > 0) {
          setRecommendations(res.data.recommended_products);
        }
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setMessages(prev => [
          ...prev, 
          { 
            role: "assistant", 
            content: "Sorry, I ran into an error connecting to my LLM service. Please check that the backend is active." 
          }
        ]);
        setLoading(false);
      });
  };

  return (
    <Box className="page-container animate-fade-in" sx={{ display: "flex", flexDirection: { xs: "column", md: "row" }, gap: 4, height: "calc(100vh - 120px)", py: 2 }}>
      
      {/* Left Chat Window */}
      <Box sx={{ flex: 1, display: "flex", flexDirection: "column", height: "100%" }}>
        <Box className="glass-panel" sx={{ p: 2, display: "flex", alignItems: "center", gap: 1.5, borderBottom: "1px solid rgba(255,255,255,0.08)", borderBottomLeftRadius: 0, borderBottomRightRadius: 0 }}>
          <SmartToyIcon sx={{ color: "#00f2fe" }} />
          <Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 700 }}>Antigravity Assistant</Typography>
            <Typography variant="caption" sx={{ color: "#00e676" }}>Online • Ready to Consult</Typography>
          </Box>
        </Box>

        {/* Message Log */}
        <Box 
          sx={{ 
            flexGrow: 1, 
            overflowY: "auto", 
            p: 3, 
            bgcolor: "rgba(255, 255, 255, 0.01)", 
            borderLeft: "1px solid rgba(255,255,255,0.05)",
            borderRight: "1px solid rgba(255,255,255,0.05)",
            display: "flex",
            flexDirection: "column",
            gap: 2.5
          }}
        >
          {messages.map((msg, idx) => (
            <Box 
              key={idx} 
              sx={{ 
                display: "flex", 
                gap: 2, 
                alignSelf: msg.role === "user" ? "flex-end" : "flex-start",
                maxWidth: "80%",
                flexDirection: msg.role === "user" ? "row-reverse" : "row"
              }}
            >
              <Avatar sx={{ bgcolor: msg.role === "user" ? "#4facfe" : "rgba(0, 242, 254, 0.1)", color: msg.role === "user" ? "#fff" : "#00f2fe", border: msg.role === "user" ? "none" : "1px solid rgba(0, 242, 254, 0.3)" }}>
                {msg.role === "user" ? <PersonIcon /> : <SmartToyIcon />}
              </Avatar>
              
              <Box>
                <Paper 
                  elevation={0}
                  sx={{ 
                    p: 2, 
                    borderRadius: "16px",
                    borderTopRightRadius: msg.role === "user" ? 0 : "16px",
                    borderTopLeftRadius: msg.role === "assistant" ? 0 : "16px",
                    bgcolor: msg.role === "user" ? "rgba(79, 172, 254, 0.15)" : "rgba(255, 255, 255, 0.03)",
                    border: "1px solid",
                    borderColor: msg.role === "user" ? "rgba(79, 172, 254, 0.3)" : "rgba(255, 255, 255, 0.06)",
                    color: "#f5f6fa"
                  }}
                >
                  <Typography variant="body2" sx={{ lineHeight: 1.5, whiteSpace: "pre-wrap" }}>
                    {msg.content}
                  </Typography>
                </Paper>
                <Typography variant="caption" sx={{ color: "var(--text-muted)", display: "block", mt: 0.5, textAlign: msg.role === "user" ? "right" : "left" }}>
                  {msg.role === "user" ? "You" : "Antigravity Assistant"}
                </Typography>
              </Box>
            </Box>
          ))}

          {/* Typing Indicator */}
          {loading && (
            <Box sx={{ display: "flex", gap: 2, alignSelf: "flex-start" }}>
              <Avatar sx={{ bgcolor: "rgba(0, 242, 254, 0.1)", color: "#00f2fe", border: "1px solid rgba(0, 242, 254, 0.3)" }}>
                <SmartToyIcon />
              </Avatar>
              <Box>
                <Paper sx={{ p: 2, borderRadius: "16px", borderTopLeftRadius: 0, bgcolor: "rgba(255, 255, 255, 0.03)", border: "1px solid rgba(255,255,255,0.06)", display: "flex", alignItems: "center", minHeight: "20px" }}>
                  <div className="typing-indicator">
                    <div className="typing-dot"></div>
                    <div className="typing-dot"></div>
                    <div className="typing-dot"></div>
                  </div>
                </Paper>
              </Box>
            </Box>
          )}
          <div ref={messagesEndRef} />
        </Box>

        {/* Input area */}
        <Box component="form" onSubmit={handleSend} className="glass-panel" sx={{ p: 2, display: "flex", gap: 1, borderTopLeftRadius: 0, borderTopRightRadius: 0 }}>
          <TextField
            fullWidth
            placeholder="Type a message (e.g. 'Help me find an electric guitar under 20k to play metal')"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            disabled={loading}
            sx={{
              "& .MuiOutlinedInput-root": {
                color: "#f5f6fa",
                "& fieldset": { borderColor: "rgba(255,255,255,0.1)" },
                "&:hover fieldset": { borderColor: "rgba(255,255,255,0.2)" },
                "&.Mui-focused fieldset": { borderColor: "#00f2fe" }
              }
            }}
          />
          <Button 
            type="submit" 
            variant="contained" 
            className="glow-btn"
            disabled={loading || !inputText.trim()}
            sx={{ px: 3, borderRadius: "8px" }}
          >
            <SendIcon />
          </Button>
        </Box>
      </Box>

      {/* Right Drawer/Panel Recommendations */}
      <Box sx={{ width: { xs: "100%", md: "350px" }, display: "flex", flexDirection: "column", height: "100%" }}>
        <Box className="glass-panel" sx={{ p: 2, display: "flex", alignItems: "center", gap: 1, borderBottom: "1px solid rgba(255,255,255,0.08)", mb: 2 }}>
          <AutoAwesomeIcon sx={{ color: "#00f2fe" }} />
          <Typography variant="subtitle1" sx={{ fontWeight: 700 }}>AI Recommendations</Typography>
        </Box>
        
        <Box sx={{ flexGrow: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: 3, pr: 1 }}>
          {recommendations.length === 0 ? (
            <Box className="glass-panel" sx={{ p: 4, textAlign: "center", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", bgcolor: "rgba(255,255,255,0.01)" }}>
              <AutoAwesomeIcon sx={{ fontSize: 40, color: "var(--text-muted)", mx: "auto", mb: 2 }} />
              <Typography variant="body2" sx={{ color: "var(--text-secondary)" }}>
                Start talking to the assistant! Recommended instruments will appear here automatically.
              </Typography>
            </Box>
          ) : (
            recommendations.map((item, idx) => (
              <Box key={idx} sx={{ minWidth: "100%" }}>
                <ProductCard 
                  product={item.product} 
                  score={item.score}
                  reason={item.reason}
                />
              </Box>
            ))
          )}
        </Box>
      </Box>
    </Box>
  );
}
