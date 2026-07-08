from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent


@CrewBase
class MarketSearchAgents():
    """MarketSearchAgents crew"""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = "src/market_search_agents/config/agents.yaml"
    tasks_config = "src/market_search_agents/config/tasks.yaml"
    
    @agent
    def senior_python_developer(self) -> Agent:
        return Agent(
            config=self.agents_config['senior_python_developer'], # type: ignore[index]
            verbose=True
        )

    @agent
    def contact_form_designer(self) -> Agent:
        return Agent(
            config=self.agents_config['contact_form_designer'], # type: ignore[index]
            verbose=True
        )

    
    @task
    def coding_task(self) -> Task:
        return Task(
            config=self.tasks_config['coding_task'],
            output_file='coding_report.md' 
        )

    @task
    def design_task(self) -> Task:
        return Task(
            config=self.tasks_config['design_task'], # type: ignore[index]
            output_file='design_report.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the MarketSearchAgents crew"""
        

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.hierarchical,
            verbose=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )
