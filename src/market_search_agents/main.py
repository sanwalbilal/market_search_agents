#!/usr/bin/env python
"""
Market Search Agents - Main Entry Point

This module provides the primary entry point for running the application.
Supports both API server mode and CLI mode.
"""

import sys
import warnings
import logging
from datetime import datetime
from pathlib import Path

from market_search_agents.crew import MarketSearchAgents
from dotenv import load_dotenv

load_dotenv()

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Create logs directory
Path('logs').mkdir(exist_ok=True)


def run():
    """
    Run the crew in CLI mode for direct analysis.
    """
    try:
        logger.info("Starting Market Search Agents in CLI mode")
        inputs = {
            'topic': 'AI and Machine Learning in 2025',
            'current_year': str(datetime.now().year)
        }
        
        result = MarketSearchAgents().crew().kickoff(inputs=inputs)
        logger.info("Crew execution completed successfully")
        return result
        
    except Exception as e:
        logger.error(f"Error running crew: {e}", exc_info=True)
        raise Exception(f"An error occurred while running the crew: {e}")


def serve():
    """
    Run the FastAPI web server.
    """
    try:
        import uvicorn
        logger.info("Starting Market Search Agents API server")
        
        uvicorn.run(
            "market_search_agents.api:app",
            host="0.0.0.0",
            port=8000,
            reload=False,
            log_level="info"
        )
    except ImportError:
        logger.error("FastAPI not installed. Install with: pip install fastapi uvicorn")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error starting server: {e}", exc_info=True)
        raise


def train(n_iterations: int = 2, input_file: str = None):
    """
    Train the crew for a specified number of iterations.
    """
    try:
        logger.info(f"Training crew for {n_iterations} iterations")
        MarketSearchAgents().crew().train(
            n_iterations=n_iterations,
            inputs={"topic": "AI Development"}
        )
        logger.info("Training completed")
    except Exception as e:
        logger.error(f"Error during training: {e}", exc_info=True)
        raise


def replay(task_id: str = None):
    """
    Replay a specific task by ID.
    """
    try:
        logger.info(f"Replaying task: {task_id}")
        MarketSearchAgents().crew().replay(task_id=task_id)
        logger.info("Replay completed")
    except Exception as e:
        logger.error(f"Error during replay: {e}", exc_info=True)
        raise


def test(n_iterations: int = 2, model: str = "gpt-4o-mini"):
    """
    Test the crew with a specified number of iterations.
    """
    try:
        logger.info(f"Testing crew with model {model} for {n_iterations} iterations")
        MarketSearchAgents().crew().test(
            n_iterations=n_iterations,
            model=model
        )
        logger.info("Testing completed")
    except Exception as e:
        logger.error(f"Error during testing: {e}", exc_info=True)
        raise


def run_with_trigger():
    """
    Run the crew with event triggers.
    """
    try:
        logger.info("Running crew with triggers")
        run()
        logger.info("Trigger execution completed")
    except Exception as e:
        logger.error(f"Error during trigger execution: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    # Parse command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "serve":
            serve()
        elif command == "train":
            n = int(sys.argv[2]) if len(sys.argv) > 2 else 2
            train(n_iterations=n)
        elif command == "test":
            n = int(sys.argv[2]) if len(sys.argv) > 2 else 2
            model = sys.argv[3] if len(sys.argv) > 3 else "gpt-4o-mini"
            test(n_iterations=n, model=model)
        elif command == "replay":
            task_id = sys.argv[2] if len(sys.argv) > 2 else None
            replay(task_id=task_id)
        else:
            print(f"Unknown command: {command}")
            print("Available commands: serve, train, test, replay, run")
            sys.exit(1)
    else:
        # Default: serve the web UI
        serve()



