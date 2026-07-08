"""
FastAPI application for Market Search Agents.
Provides REST API endpoints for running market research analysis.
"""

import logging
import json
from pathlib import Path
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from market_search_agents.crew import MarketSearchAgents

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Market Search Agents",
    description="AI-powered market research and analysis platform",
    version="1.0.0",
)

# Storage for results
RESULTS_DIR = Path(__file__).parent.parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)


class ResearchRequest(BaseModel):
    """Request model for research analysis."""
    topic: str = Field(..., min_length=1, max_length=500, description="Topic to research")
    analysis_id: Optional[str] = Field(None, description="Optional analysis ID for tracking")


class ResearchResponse(BaseModel):
    """Response model for research results."""
    analysis_id: str
    topic: str
    status: str = "processing"
    timestamp: str
    technical_insights: Optional[str] = None
    ui_recommendations: Optional[str] = None
    errors: Optional[list[str]] = None


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    timestamp: str
    version: str


def generate_analysis_id(topic: str) -> str:
    """Generate unique analysis ID."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    topic_slug = topic.lower().replace(" ", "_")[:20]
    return f"{topic_slug}_{timestamp}"


@app.get("/", response_class=FileResponse)
async def root():
    """Serve the main HTML page."""
    html_path = Path(__file__).parent / "static" / "index.html"
    if not html_path.exists():
        logger.warning(f"HTML file not found at {html_path}")
        return JSONResponse(
            {"error": "Frontend not found"},
            status_code=404
        )
    return html_path


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


@app.post("/api/analyze", response_model=ResearchResponse)
async def analyze_market(request: ResearchRequest, background_tasks: BackgroundTasks):
    """
    Submit a market research analysis request.
    """
    try:
        # Validate input
        if not request.topic.strip():
            raise HTTPException(status_code=400, detail="Topic cannot be empty")

        # Generate analysis ID
        analysis_id = request.analysis_id or generate_analysis_id(request.topic)
        logger.info(f"Starting analysis: {analysis_id} for topic: {request.topic}")

        # Run crew in background
        background_tasks.add_task(
            run_market_analysis,
            topic=request.topic,
            analysis_id=analysis_id
        )

        return ResearchResponse(
            analysis_id=analysis_id,
            topic=request.topic,
            status="queued",
            timestamp=datetime.now().isoformat()
        )

    except Exception as e:
        logger.error(f"Error in analyze endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/api/results/{analysis_id}")
async def get_results(analysis_id: str):
    """Retrieve analysis results."""
    try:
        result_file = RESULTS_DIR / f"{analysis_id}.json"
        
        if not result_file.exists():
            raise HTTPException(status_code=404, detail="Analysis not found or still processing")
        
        with open(result_file, "r") as f:
            return json.load(f)
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving results: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve results")


@app.get("/api/analyses")
async def list_analyses():
    """List all completed analyses."""
    try:
        analyses = []
        for result_file in RESULTS_DIR.glob("*.json"):
            with open(result_file, "r") as f:
                data = json.load(f)
                analyses.append({
                    "analysis_id": data.get("analysis_id"),
                    "topic": data.get("topic"),
                    "timestamp": data.get("timestamp"),
                    "status": data.get("status")
                })
        return {"analyses": sorted(analyses, key=lambda x: x["timestamp"], reverse=True)}
    except Exception as e:
        logger.error(f"Error listing analyses: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to list analyses")


def run_market_analysis(topic: str, analysis_id: str):
    """Execute the market analysis crew."""
    result_data: ResearchResponse = {
        "analysis_id": analysis_id,
        "topic": topic,
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "technical_insights": None,
        "ui_recommendations": None,
        "errors": []
    }

    try:
        logger.info(f"Running crew analysis for: {topic}")
        
        # Initialize and run the crew
        inputs = {
            'topic': topic,
            'current_year': str(datetime.now().year)
        }
        
        crew = MarketSearchAgents()
        analysis_result = crew.crew().kickoff(inputs=inputs)
        
        # Parse results from output files
        coding_file = Path("coding_report.md")
        design_file = Path("design_report.md")
        
        if coding_file.exists():
            with open(coding_file, "r") as f:
                result_data["technical_insights"] = f.read()
            coding_file.unlink()  # Clean up
            
        if design_file.exists():
            with open(design_file, "r") as f:
                result_data["ui_recommendations"] = f.read()
            design_file.unlink()  # Clean up
        
        result_data["status"] = "completed"
        logger.info(f"Analysis completed: {analysis_id}")
        
    except Exception as e:
        logger.error(f"Error during crew execution: {str(e)}")
        result_data["status"] = "failed"
        result_data["errors"] = [str(e)]
    
    # Save results
    result_file = RESULTS_DIR / f"{analysis_id}.json"
    with open(result_file, "w") as f:
        json.dump(result_data, f, indent=2)


# Mount static files
try:
    static_dir = Path(__file__).parent / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
except Exception as e:
    logger.warning(f"Could not mount static files: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
