import React, { useState, useEffect } from "react";
import axios from "axios";
import { Grid, Box, Typography, Button, FormControl, InputLabel, Select, MenuItem, Slider, CircularProgress } from "@mui/material";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from "recharts";
import AutoAwesomeIcon from "@mui/icons-material/AutoAwesome";
import InsertChartIcon from "@mui/icons-material/InsertChart";
import ProductCard from "../components/ProductCard";

const genresList = ["Bollywood", "Pop", "Classical", "Rock", "Jazz", "Electronic", "Blues", "Folk", "Metal"];
const skillLevelsList = ["Beginner", "Intermediate", "Advanced"];

const COLORS = ["#00f2fe", "#4facfe", "#8a2be2", "#00e676", "#ff6b6b", "#ffb400", "#e2a0ff", "#fda085"];

export default function Dashboard() {
  // Recommendations state
  const [genre, setGenre] = useState("Bollywood");
  const [skill, setSkill] = useState("Beginner");
  const [budget, setBudget] = useState(15000);
  const [recommendations, setRecommendations] = useState([]);
  const [recLoading, setRecLoading] = useState(false);
  const [recError, setRecError] = useState(null);

  // Statistics state
  const [products, setProducts] = useState([]);
  const [statsLoading, setStatsLoading] = useState(true);
  const [catData, setCatData] = useState([]);
  const [brandData, setBrandData] = useState([]);
  const [skillData, setSkillData] = useState([]);

  useEffect(() => {
    // Fetch statistics data on load
    axios.get("http://localhost:8000/api/products")
      .then(res => {
        const data = res.data;
        setProducts(data);

        // Calculate Category distribution
        const catMap = {};
        // Calculate Brand distribution
        const brandMap = {};
        // Calculate Skill level distribution
        const skillMap = {};

        data.forEach(p => {
          catMap[p.category] = (catMap[p.category] || 0) + 1;
          brandMap[p.brand] = (brandMap[p.brand] || 0) + 1;
          skillMap[p.skill_level] = (skillMap[p.skill_level] || 0) + 1;
        });

        const formattedCat = Object.keys(catMap).map(k => ({ name: k, count: catMap[k] })).sort((a,b) => b.count - a.count).slice(0, 8);
        const formattedBrand = Object.keys(brandMap).map(k => ({ name: k, value: brandMap[k] })).sort((a,b) => b.value - a.value).slice(0, 6);
        const formattedSkill = Object.keys(skillMap).map(k => ({ name: k, count: skillMap[k] }));

        setCatData(formattedCat);
        setBrandData(formattedBrand);
        setSkillData(formattedSkill);
        setStatsLoading(false);
      })
      .catch(err => {
        console.error("Error fetching stats products", err);
        setStatsLoading(false);
      });

    // Run initial recommendation
    fetchRecommendations();
  }, []);

  const fetchRecommendations = () => {
    setRecLoading(true);
    setRecError(null);
    axios.post("http://localhost:8000/api/ai/recommend", {
      user_preferences: {
        genre,
        skill_level: skill,
        budget
      }
    })
      .then(res => {
        setRecommendations(res.data);
        setRecLoading(false);
      })
      .catch(err => {
        console.error(err);
        setRecError("Could not retrieve dashboard recommendations. Check server endpoints.");
        setRecLoading(false);
      });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    fetchRecommendations();
  };

  return (
    <Box className="page-container animate-fade-in">
      <Typography variant="h3" sx={{ fontFamily: "'Outfit', sans-serif", fontWeight: 800, mb: 1 }}>
        Recommendations Dashboard
      </Typography>
      <Typography variant="body1" sx={{ color: "var(--text-secondary)", mb: 6 }}>
        Input your preferences to generate instant recommendation models or inspect market distribution graphs.
      </Typography>

      <Grid container spacing={4} sx={{ mb: 8 }}>
        {/* Preference Selector Form */}
        <Grid item xs={12} md={4}>
          <Box className="glass-panel" sx={{ p: 4, height: "100%", bgcolor: "rgba(255, 255, 255, 0.01)" }}>
            <Box sx={{ display: "flex", alignItems: "center", gap: 1, mb: 3 }}>
              <AutoAwesomeIcon sx={{ color: "#00f2fe" }} />
              <Typography variant="h5" sx={{ fontWeight: 700 }}>Sound Matcher</Typography>
            </Box>

            <Box component="form" onSubmit={handleSubmit} sx={{ display: "flex", flexDirection: "column", gap: 3.5 }}>
              <FormControl fullWidth>
                <InputLabel id="genre-select-label" sx={{ color: "#a0aec0" }}>Music Genre</InputLabel>
                <Select
                  labelId="genre-select-label"
                  value={genre}
                  label="Music Genre"
                  onChange={(e) => setGenre(e.target.value)}
                  sx={{
                    color: "#f5f6fa",
                    ".MuiOutlinedInput-notchedOutline": { borderColor: "rgba(255,255,255,0.1)" },
                    "&:hover .MuiOutlinedInput-notchedOutline": { borderColor: "rgba(255,255,255,0.2)" },
                    "&.Mui-focused .MuiOutlinedInput-notchedOutline": { borderColor: "#00f2fe" }
                  }}
                >
                  {genresList.map(g => (
                    <MenuItem key={g} value={g}>{g}</MenuItem>
                  ))}
                </Select>
              </FormControl>

              <FormControl fullWidth>
                <InputLabel id="skill-select-label" sx={{ color: "#a0aec0" }}>Skill Level</InputLabel>
                <Select
                  labelId="skill-select-label"
                  value={skill}
                  label="Skill Level"
                  onChange={(e) => setSkill(e.target.value)}
                  sx={{
                    color: "#f5f6fa",
                    ".MuiOutlinedInput-notchedOutline": { borderColor: "rgba(255,255,255,0.1)" },
                    "&:hover .MuiOutlinedInput-notchedOutline": { borderColor: "rgba(255,255,255,0.2)" },
                    "&.Mui-focused .MuiOutlinedInput-notchedOutline": { borderColor: "#00f2fe" }
                  }}
                >
                  {skillLevelsList.map(s => (
                    <MenuItem key={s} value={s}>{s}</MenuItem>
                  ))}
                </Select>
              </FormControl>

              <Box>
                <Typography id="budget-slider" gutterBottom sx={{ color: "#a0aec0", mb: 1, fontWeight: 700 }}>
                  Max Budget: ₹{budget.toLocaleString("en-IN")}
                </Typography>
                <Slider
                  value={budget}
                  onChange={(e, val) => setBudget(val)}
                  valueLabelDisplay="auto"
                  min={1000}
                  max={220000}
                  step={5000}
                  sx={{
                    color: "#00f2fe",
                    "& .MuiSlider-valueLabel": { bgcolor: "var(--bg-tertiary)", color: "#f5f6fa" }
                  }}
                />
              </Box>

              <Button
                type="submit"
                variant="contained"
                className="glow-btn"
                fullWidth
                disabled={recLoading}
                sx={{ py: 1.5 }}
              >
                {recLoading ? <CircularProgress size={24} color="inherit" /> : "Generate Recommendations"}
              </Button>
            </Box>
          </Box>
        </Grid>

        {/* Dashboard Recommendations Results */}
        <Grid item xs={12} md={8}>
          <Box sx={{ minHeight: "350px", display: "flex", flexDirection: "column" }}>
            <Typography variant="h5" sx={{ fontWeight: 700, mb: 3, display: "flex", alignItems: "center", gap: 1 }}>
              <AutoAwesomeIcon sx={{ color: "#00f2fe" }} />
              Dashboard Recommendations
            </Typography>

            {recError && (
              <Box sx={{ p: 3, bgcolor: "rgba(239, 83, 80, 0.1)", border: "1px solid #ef5350", borderRadius: "8px", color: "#ef5350" }}>
                <Typography>{recError}</Typography>
              </Box>
            )}

            {recLoading ? (
              <Box sx={{ display: "flex", justifyContent: "center", alignItems: "center", flexGrow: 1 }}>
                <CircularProgress sx={{ color: "#00f2fe" }} />
              </Box>
            ) : recommendations.length === 0 ? (
              <Box className="glass-panel" sx={{ p: 6, textAlign: "center", bgcolor: "rgba(255,255,255,0.01)", flexGrow: 1, display: "flex", flexDirection: "column", justifyContent: "center" }}>
                <Typography variant="h6" sx={{ color: "var(--text-secondary)" }}>No items match your target budget</Typography>
                <Typography variant="body2" sx={{ color: "var(--text-muted)", mt: 1 }}>Try increasing your budget limit or choosing another skill group.</Typography>
              </Box>
            ) : (
              <Grid container spacing={3}>
                {recommendations.slice(0, 2).map((item, idx) => (
                  <Grid item xs={12} sm={6} key={idx}>
                    <ProductCard 
                      product={item.product} 
                      score={item.score}
                      reason={item.reason}
                    />
                  </Grid>
                ))}
              </Grid>
            )}
          </Box>
        </Grid>
      </Grid>

      <Divider sx={{ borderColor: "rgba(255,255,255,0.08)", my: 6 }} />

      {/* Market Statistics Section */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" sx={{ fontFamily: "'Outfit', sans-serif", fontWeight: 800, mb: 4, display: "flex", alignItems: "center", gap: 1.5 }}>
          <InsertChartIcon sx={{ color: "#00f2fe" }} />
          Catalog Data Visualization
        </Typography>

        {statsLoading ? (
          <Box sx={{ display: "flex", justifyContent: "center", py: 6 }}>
            <CircularProgress sx={{ color: "#00f2fe" }} />
          </Box>
        ) : (
          <Grid container spacing={4}>
            {/* Category Chart */}
            <Grid item xs={12} md={6}>
              <Box className="glass-panel" sx={{ p: 3, height: "350px", display: "flex", flexDirection: "column" }}>
                <Typography variant="subtitle1" sx={{ fontWeight: 700, mb: 2, textAlign: "center" }}>
                  Product Distribution by Category (Top 8)
                </Typography>
                <Box sx={{ flexGrow: 1, width: "100%" }}>
                  <ResponsiveContainer width="100%" height="95%">
                    <BarChart data={catData} margin={{ bottom: 20 }}>
                      <XAxis dataKey="name" stroke="#a0aec0" fontSize={10} tickLine={false} angle={-30} textAnchor="end" />
                      <YAxis stroke="#a0aec0" fontSize={10} tickLine={false} allowDecimals={false} />
                      <Tooltip contentStyle={{ bgcolor: "var(--bg-tertiary)", borderColor: "rgba(255,255,255,0.08)", color: "#f5f6fa" }} />
                      <Bar dataKey="count" fill="url(#barCyanGradient)" radius={[4, 4, 0, 0]}>
                        <defs>
                          <linearGradient id="barCyanGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#00f2fe" />
                            <stop offset="100%" stopColor="#4facfe" />
                          </linearGradient>
                        </defs>
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </Box>
              </Box>
            </Grid>

            {/* Brand share pie chart */}
            <Grid item xs={12} md={6}>
              <Box className="glass-panel" sx={{ p: 3, height: "350px", display: "flex", flexDirection: "column" }}>
                <Typography variant="subtitle1" sx={{ fontWeight: 700, mb: 2, textAlign: "center" }}>
                  Brand Representation (Top 6)
                </Typography>
                <Box sx={{ flexGrow: 1, width: "100%" }}>
                  <ResponsiveContainer width="100%" height="95%">
                    <PieChart>
                      <Pie
                        data={brandData}
                        cx="50%"
                        cy="45%"
                        labelLine={false}
                        outerRadius={80}
                        dataKey="value"
                      >
                        {brandData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip contentStyle={{ bgcolor: "var(--bg-tertiary)", borderColor: "rgba(255,255,255,0.08)", color: "#f5f6fa" }} />
                      <Legend verticalAlign="bottom" height={36} wrapperStyle={{ fontSize: "11px", color: "#a0aec0" }} />
                    </PieChart>
                  </ResponsiveContainer>
                </Box>
              </Box>
            </Grid>
          </Grid>
        )}
      </Box>
    </Box>
  );
}
