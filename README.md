# Market Search Agents 🔍

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![License](https://img.shields.io/badge/license-MIT-green)

Market Search Agents is a small full-stack prototype for generating market and product research insights with AI. It combines a FastAPI backend, a polished HTML/CSS interface, and CrewAI-based analysis flows for technical and UX recommendations.

## ✨ What it includes

- A responsive web UI for submitting research topics and viewing results
- A FastAPI backend with health, analysis, and history endpoints
- A two-agent workflow for technical analysis and UI/UX recommendations
- Result persistence in the results folder for later review
- Simple export/share actions from the interface

## 🚀 Quick start

### 1. Install dependencies

```bash
cd d:\market_search_agents
pip install -r requirements.txt
```

### 2. Set up environment variables

Create a .env file with at least:

```bash
OPENAI_API_KEY=your-key-here
```

### 3. Run the app

```bash
set PYTHONPATH=src
python -m market_search_agents.main serve
```

Then open http://localhost:8000 in your browser.

## 🧪 Available commands

```bash
set PYTHONPATH=src
python -m market_search_agents.main serve
python -m market_search_agents.main test 2
python -m market_search_agents.main train 2
python -m market_search_agents.main replay <task_id>
```

## 🌐 Web interface

The UI includes:

1. A form for starting a new analysis
2. A live status panel for queued, running, completed, or failed jobs
3. A results section for technical insights and UI/UX recommendations
4. A history view for previously completed analyses

## 🔌 API endpoints

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/api/analyze -H "Content-Type: application/json" -d '{"topic":"Python Web Development"}'
curl http://localhost:8000/api/results/<analysis_id>
curl http://localhost:8000/api/analyses
```

## 📁 Project structure

```text
market_search_agents/
├── src/market_search_agents/
│   ├── api.py
│   ├── crew.py
│   ├── main.py
│   ├── config/
│   │   ├── agents.yaml
│   │   └── tasks.yaml
│   ├── static/
│   │   ├── index.html
│   │   ├── app.js
│   │   └── style.css
│   └── tools/
├── tests/
├── results/
└── README.md
```

## 🛠️ Notes

- The app is designed to work as a local prototype first; you may need to install CrewAI and its dependencies before running full analysis jobs.
- If the analysis pipeline is unavailable, the UI will still load and the API health endpoint will respond.
- Results are stored as JSON files in the results folder after each run.

- Form field specifications
- Validation logic design
- Accessibility compliance (WCAG)
- Responsive design considerations

## 🔐 Security

- API keys stored in environment variables (never committed)
- No sensitive data in logs
- Input validation on all endpoints
- Rate limiting ready (configure as needed)
- Docker security scanning recommended

## 📈 Performance

- **Response Time**: <5 minutes for typical analysis
- **Memory Usage**: ~1-2GB per analysis
- **Concurrent Requests**: Scales with CPU/memory
- **Caching**: Results cached for 24 hours

## 🐛 Troubleshooting

### Issue: "OpenAI API key not found"
**Solution**: Ensure `.env` file exists and contains `OPENAI_API_KEY`

### Issue: "Port 8000 already in use"
**Solution**: Use different port:
```bash
python -m uvicorn market_search_agents.api:app --port 8001
```

### Issue: "Module not found"
**Solution**: Reinstall dependencies:
```bash
pip install -r requirements.txt --force-reinstall
```

### Issue: Slow analysis
**Solution**: Use faster model:
```bash
export OPENAI_MODEL_NAME=gpt-4o-mini
```

## 📚 Documentation

- [Deployment Guide](DEPLOYMENT.md) - Production deployment instructions
- [CrewAI Docs](https://docs.crewai.com) - Framework documentation
- [OpenAI Docs](https://platform.openai.com/docs) - LLM API reference

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## 🙋 Support

- **Issues**: Report on GitHub Issues
- **Questions**: Check existing discussions
- **Docs**: See DEPLOYMENT.md and code comments

## 🎓 Learn More

- **CrewAI**: [https://crewai.com](https://crewai.com)
- **FastAPI**: [https://fastapi.tiangolo.com](https://fastapi.tiangolo.com)
- **OpenAI**: [https://openai.com](https://openai.com)

---

**Built with ❤️ using CrewAI, FastAPI, and modern web technologies.**

- [Join our Discord](https://discord.com/invite/X4JWnZnxPb)
- [Chat with our docs](https://chatg.pt/DWjSBZn)

Let's create wonders together with the power and simplicity of crewAI.
