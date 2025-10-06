// IPL Analytics Dashboard - Advanced JavaScript
// Enhanced interactions and animations

class IPLDashboard {
    constructor() {
        this.options = {};
        this.currentTab = 'season-insights';
        this.charts = {};
        this.init();
    }

    async init() {
        await this.loadOptions();
        this.setupEventListeners();
        this.initAnimations();
        this.loadInitialData();
    }

    async loadOptions() {
        try {
            const response = await fetch('/api/get_options');
            this.options = await response.json();
            this.populateDropdowns();
        } catch (error) {
            console.error('Error loading options:', error);
            this.showNotification('Error loading data options', 'error');
        }
    }

    populateDropdowns() {
        // Season dropdown
        const seasonSelect = document.getElementById('season-select');
        if (seasonSelect) {
            seasonSelect.innerHTML = '';
            this.options.seasons.forEach(season => {
                const option = document.createElement('option');
                option.value = season;
                option.textContent = season;
                seasonSelect.appendChild(option);
            });
        }

        // Venue dropdowns
        const venueSelects = ['venue-select', 'match-venue-select'];
        venueSelects.forEach(selectId => {
            const select = document.getElementById(selectId);
            if (select) {
                select.innerHTML = '';
                this.options.venues.forEach(venue => {
                    if (selectId === 'match-venue-select' && venue === 'All Venues') return;
                    const option = document.createElement('option');
                    option.value = venue;
                    option.textContent = venue;
                    select.appendChild(option);
                });
            }
        });

        // Team dropdowns
        const teamSelects = ['team1-select', 'team2-select'];
        teamSelects.forEach(selectId => {
            const select = document.getElementById(selectId);
            if (select) {
                select.innerHTML = '<option value="">Select Team</option>';
                this.options.teams.forEach(team => {
                    const option = document.createElement('option');
                    option.value = team;
                    option.textContent = team;
                    select.appendChild(option);
                });
            }
        });
    }

    setupEventListeners() {
        // Tab switching
        document.querySelectorAll('.tab-button').forEach(button => {
            button.addEventListener('click', (e) => {
                const tabId = e.target.getAttribute('data-tab');
                this.showTab(tabId);
            });
        });

        // Dropdown changes
        const seasonSelect = document.getElementById('season-select');
        if (seasonSelect) {
            seasonSelect.addEventListener('change', () => this.loadSeasonInsights());
        }

        const venueSelect = document.getElementById('venue-select');
        if (venueSelect) {
            venueSelect.addEventListener('change', () => this.loadVenueImpact());
        }

        // Prediction button
        const predictButton = document.getElementById('predict-button');
        if (predictButton) {
            predictButton.addEventListener('click', () => this.predictMatch());
        }

        // Add smooth scrolling to all internal links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    }

    initAnimations() {
        // Intersection Observer for scroll animations
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, observerOptions);

        // Observe all metric cards and chart containers
        document.querySelectorAll('.metric-card, .chart-container').forEach(el => {
            el.style.opacity = '0';
            el.style.transform = 'translateY(30px)';
            el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
            observer.observe(el);
        });

        // Add hover effects to interactive elements
        this.addHoverEffects();
    }

    addHoverEffects() {
        // Add ripple effect to buttons
        document.querySelectorAll('button').forEach(button => {
            button.addEventListener('click', function(e) {
                const ripple = document.createElement('span');
                const rect = this.getBoundingClientRect();
                const size = Math.max(rect.width, rect.height);
                const x = e.clientX - rect.left - size / 2;
                const y = e.clientY - rect.top - size / 2;
                
                ripple.style.width = ripple.style.height = size + 'px';
                ripple.style.left = x + 'px';
                ripple.style.top = y + 'px';
                ripple.classList.add('ripple');
                
                this.appendChild(ripple);
                
                setTimeout(() => {
                    ripple.remove();
                }, 600);
            });
        });

        // Add floating animation to metric cards
        document.querySelectorAll('.metric-card').forEach((card, index) => {
            card.style.animationDelay = `${index * 0.1}s`;
            card.classList.add('float-animation');
        });
    }

    showTab(tabId) {
        // Hide all tabs
        document.querySelectorAll('.tab-content').forEach(tab => {
            tab.classList.remove('active');
        });
        document.querySelectorAll('.tab-button').forEach(button => {
            button.classList.remove('active');
        });

        // Show selected tab
        const selectedTab = document.getElementById(tabId);
        const selectedButton = document.querySelector(`[data-tab="${tabId}"]`);
        
        if (selectedTab && selectedButton) {
            selectedTab.classList.add('active');
            selectedButton.classList.add('active');
            this.currentTab = tabId;

            // Load data for the tab
            this.loadTabData(tabId);
        }
    }

    loadTabData(tabId) {
        switch(tabId) {
            case 'season-insights':
                this.loadSeasonInsights();
                break;
            case 'venue-impact':
                this.loadVenueImpact();
                break;
            case 'head-to-head':
                // Load when teams are selected
                break;
            case 'orange-purple-cap':
                this.loadCapTracker();
                break;
            case 'player-career':
                // Load when player is selected
                break;
        }
    }

    loadInitialData() {
        this.loadSeasonInsights();
    }

    async loadSeasonInsights() {
        const season = document.getElementById('season-select')?.value || 'All Seasons';
        
        try {
            this.showLoading('season-metrics');
            const response = await fetch(`/api/season_insights?season=${encodeURIComponent(season)}`);
            const data = await response.json();
            
            this.updateSeasonMetrics(data.metrics);
            this.createSeasonCharts(data);
            
        } catch (error) {
            console.error('Error loading season insights:', error);
            this.showNotification('Error loading season data', 'error');
        }
    }

    updateSeasonMetrics(metrics) {
        const metricsContainer = document.getElementById('season-metrics');
        if (!metricsContainer) return;

        const metricsHtml = `
            <div class="metric-card hover-lift">
                <h3>Total Runs</h3>
                <div class="value">${this.formatNumber(metrics.total_runs)}</div>
                <div class="subtitle">Runs scored</div>
            </div>
            <div class="metric-card hover-lift">
                <h3>Total Wickets</h3>
                <div class="value">${this.formatNumber(metrics.total_wickets)}</div>
                <div class="subtitle">Wickets taken</div>
            </div>
            <div class="metric-card hover-lift">
                <h3>Total Matches</h3>
                <div class="value">${this.formatNumber(metrics.total_matches)}</div>
                <div class="subtitle">Matches played</div>
            </div>
            <div class="metric-card hover-lift">
                <h3>Sixes Hit</h3>
                <div class="value">${this.formatNumber(metrics.total_sixes)}</div>
                <div class="subtitle">Maximum hits</div>
            </div>
            <div class="metric-card hover-lift">
                <h3>Fours Hit</h3>
                <div class="value">${this.formatNumber(metrics.total_fours)}</div>
                <div class="subtitle">Boundary hits</div>
            </div>
        `;
        
        metricsContainer.innerHTML = metricsHtml;
        this.animateMetrics();
    }

    createSeasonCharts(data) {
        // Team runs chart
        const teamRunsTrace = {
            x: data.team_runs.teams,
            y: data.team_runs.runs,
            type: 'bar',
            marker: {
                color: data.team_runs.runs,
                colorscale: 'Viridis',
                line: {
                    color: 'rgba(255,255,255,0.2)',
                    width: 1
                }
            },
            name: 'Runs',
            hovertemplate: '<b>%{x}</b><br>Runs: %{y:,}<extra></extra>'
        };

        const layout = {
            title: {
                text: 'Runs Scored by Team',
                font: { color: 'white', size: 18 }
            },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: 'white' },
            xaxis: {
                gridcolor: 'rgba(255,255,255,0.1)',
                tickangle: -45
            },
            yaxis: {
                gridcolor: 'rgba(255,255,255,0.1)'
            },
            height: 400,
            margin: { t: 50, b: 100, l: 50, r: 50 }
        };

        Plotly.newPlot('season-charts', [teamRunsTrace], layout, {
            responsive: true,
            displayModeBar: false
        });

        // Top batsmen chart
        const batsmenTrace = {
            x: data.top_batsmen.runs,
            y: data.top_batsmen.players,
            type: 'bar',
            orientation: 'h',
            marker: {
                color: data.top_batsmen.runs,
                colorscale: 'Plasma',
                line: {
                    color: 'rgba(255,255,255,0.2)',
                    width: 1
                }
            },
            name: 'Runs',
            hovertemplate: '<b>%{y}</b><br>Runs: %{x:,}<extra></extra>'
        };

        const batsmenLayout = {
            title: {
                text: 'Top Run Scorers',
                font: { color: 'white', size: 18 }
            },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: 'white' },
            xaxis: {
                gridcolor: 'rgba(255,255,255,0.1)'
            },
            yaxis: {
                gridcolor: 'rgba(255,255,255,0.1)'
            },
            height: 400,
            margin: { t: 50, b: 50, l: 150, r: 50 }
        };

        Plotly.newPlot('top-batsmen-chart', [batsmenTrace], batsmenLayout, {
            responsive: true,
            displayModeBar: false
        });
    }

    async loadVenueImpact() {
        const venue = document.getElementById('venue-select')?.value || 'All Venues';
        
        try {
            this.showLoading('venue-metrics');
            const response = await fetch(`/api/venue_impact?venue=${encodeURIComponent(venue)}`);
            const data = await response.json();
            
            this.updateVenueMetrics(data.metrics);
            this.createVenueCharts(data);
            
        } catch (error) {
            console.error('Error loading venue impact:', error);
            this.showNotification('Error loading venue data', 'error');
        }
    }

    updateVenueMetrics(metrics) {
        const metricsContainer = document.getElementById('venue-metrics');
        if (!metricsContainer) return;

        const metricsHtml = `
            <div class="metric-card hover-lift">
                <h3>Total Matches</h3>
                <div class="value">${metrics.total_matches}</div>
                <div class="subtitle">Matches played</div>
            </div>
            <div class="metric-card hover-lift">
                <h3>Avg 1st Innings</h3>
                <div class="value">${metrics.avg_first_innings}</div>
                <div class="subtitle">Average score</div>
            </div>
            <div class="metric-card hover-lift">
                <h3>Avg 2nd Innings</h3>
                <div class="value">${metrics.avg_second_innings}</div>
                <div class="subtitle">Average score</div>
            </div>
            <div class="metric-card hover-lift">
                <h3>Toss Impact</h3>
                <div class="value">${metrics.toss_impact}%</div>
                <div class="subtitle">Toss winners who win</div>
            </div>
        `;
        
        metricsContainer.innerHTML = metricsHtml;
        this.animateMetrics();
    }

    createVenueCharts(data) {
        // Toss decision pie chart
        const pieTrace = {
            labels: data.toss_decisions.labels,
            values: data.toss_decisions.values,
            type: 'pie',
            marker: {
                colors: ['#667eea', '#764ba2', '#f093fb', '#f5576c'],
                line: {
                    color: 'rgba(255,255,255,0.2)',
                    width: 2
                }
            },
            textfont: { color: 'white' },
            hovertemplate: '<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
        };

        const pieLayout = {
            title: {
                text: 'Toss Decision Distribution',
                font: { color: 'white', size: 18 }
            },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            font: { color: 'white' },
            height: 400,
            showlegend: true,
            legend: {
                font: { color: 'white' }
            }
        };

        Plotly.newPlot('venue-charts', [pieTrace], pieLayout, {
            responsive: true,
            displayModeBar: false
        });
    }

    async predictMatch() {
        const team1 = document.getElementById('team1-select')?.value;
        const team2 = document.getElementById('team2-select')?.value;
        const venue = document.getElementById('match-venue-select')?.value;
        const tossWinner = document.getElementById('toss-winner-select')?.value;
        const tossDecision = document.getElementById('toss-decision-select')?.value;

        if (!team1 || !team2 || !venue) {
            this.showNotification('Please select all required fields', 'warning');
            return;
        }

        if (team1 === team2) {
            this.showNotification('Please select different teams', 'warning');
            return;
        }

        const actualTossWinner = tossWinner === 'Team 1' ? team1 : team2;

        try {
            this.showLoading('prediction-result');
            
            const response = await fetch('/api/match_predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    team1: team1,
                    team2: team2,
                    venue: venue,
                    toss_winner: actualTossWinner,
                    toss_decision: tossDecision
                })
            });

            const data = await response.json();
            this.displayPredictionResult(data, team1, team2);

        } catch (error) {
            console.error('Error predicting match:', error);
            this.showNotification('Error making prediction', 'error');
        }
    }

    displayPredictionResult(data, team1, team2) {
        const resultContainer = document.getElementById('prediction-result');
        if (!resultContainer) return;

        const resultHtml = `
            <div class="prediction-result">
                <h2>🏆 Match Prediction</h2>
                <h3>Predicted Winner: <span class="gradient-text">${data.predicted_winner}</span></h3>
                <p><strong>Confidence:</strong> ${data.confidence}%</p>
                <div style="display: flex; justify-content: space-around; margin-top: 20px;">
                    <div class="team-prob">
                        <h4>${team1}</h4>
                        <div class="prob-bar">
                            <div class="prob-fill" style="width: ${data.team1_prob}%"></div>
                        </div>
                        <p>${data.team1_prob}%</p>
                    </div>
                    <div class="team-prob">
                        <h4>${team2}</h4>
                        <div class="prob-bar">
                            <div class="prob-fill" style="width: ${data.team2_prob}%"></div>
                        </div>
                        <p>${data.team2_prob}%</p>
                    </div>
                </div>
            </div>
        `;
        
        resultContainer.innerHTML = resultHtml;
        
        // Animate probability bars
        setTimeout(() => {
            document.querySelectorAll('.prob-fill').forEach(bar => {
                bar.style.transition = 'width 1.5s ease-out';
            });
        }, 100);
    }

    showLoading(containerId) {
        const container = document.getElementById(containerId);
        if (container) {
            container.innerHTML = '<div class="loading">Loading...</div>';
        }
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 8px;
            color: white;
            font-weight: 600;
            z-index: 1000;
            transform: translateX(100%);
            transition: transform 0.3s ease;
        `;
        
        if (type === 'error') {
            notification.style.background = 'linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%)';
        } else if (type === 'warning') {
            notification.style.background = 'linear-gradient(135deg, #fc4a1a 0%, #f7b733 100%)';
        } else {
            notification.style.background = 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)';
        }
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.style.transform = 'translateX(0)';
        }, 100);
        
        setTimeout(() => {
            notification.style.transform = 'translateX(100%)';
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 300);
        }, 3000);
    }

    formatNumber(num) {
        return new Intl.NumberFormat().format(num);
    }

    animateMetrics() {
        document.querySelectorAll('.metric-card .value').forEach((element, index) => {
            const finalValue = parseInt(element.textContent.replace(/,/g, ''));
            let currentValue = 0;
            const increment = finalValue / 50;
            const timer = setInterval(() => {
                currentValue += increment;
                if (currentValue >= finalValue) {
                    currentValue = finalValue;
                    clearInterval(timer);
                }
                element.textContent = this.formatNumber(Math.floor(currentValue));
            }, 30 + index * 10);
        });
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new IPLDashboard();
});

// Add CSS for ripple effect
const style = document.createElement('style');
style.textContent = `
    .ripple {
        position: absolute;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.3);
        transform: scale(0);
        animation: ripple-animation 0.6s linear;
        pointer-events: none;
    }
    
    @keyframes ripple-animation {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    .float-animation {
        animation: float 6s ease-in-out infinite;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .prob-bar {
        width: 100%;
        height: 8px;
        background: rgba(255,255,255,0.2);
        border-radius: 4px;
        overflow: hidden;
        margin: 10px 0;
    }
    
    .prob-fill {
        height: 100%;
        background: linear-gradient(90deg, #667eea, #764ba2);
        width: 0%;
        border-radius: 4px;
    }
    
    .team-prob {
        text-align: center;
        flex: 1;
        margin: 0 10px;
    }
`;
document.head.appendChild(style);
