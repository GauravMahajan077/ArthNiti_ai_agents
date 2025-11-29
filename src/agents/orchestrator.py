# src/agents/orchestrator.py
"""
Orchestrator Agent that manages the flow of all agents, performs system health checks,
and provides additional monitoring and coordination features.
"""

import asyncio
import time
import psutil
import os
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self):
        self.agents_status = {}
        self.system_metrics = {}
        self.workflow_history = []
        self.health_check_interval = 60  # seconds
        self.is_running = False
    
    async def initialize_system(self, users_csv: str, tx_csv: str, loans_csv: str) -> Dict[str, Any]:
        """
        Initialize the system by checking data files and loading initial data.
        
        Args:
            users_csv: Path to users CSV file
            tx_csv: Path to transactions CSV file
            loans_csv: Path to loans CSV file
            
        Returns:
            Dictionary containing initialization status and loaded data info
        """
        logger.info("Initializing system...")
        
        # Check if data files exist
        files_exist = {
            "users_csv": os.path.exists(users_csv),
            "tx_csv": os.path.exists(tx_csv),
            "loans_csv": os.path.exists(loans_csv)
        }
        
        if not all(files_exist.values()):
            missing_files = [k for k, v in files_exist.items() if not v]
            raise FileNotFoundError(f"Missing required data files: {missing_files}")
        
        # Load data to check integrity
        try:
            users_df = pd.read_csv(users_csv, nrows=5)  # Just read first 5 rows for validation
            tx_df = pd.read_csv(tx_csv, nrows=5)
            loans_df = pd.read_csv(loans_csv, nrows=5)
            
            data_info = {
                "users_count": len(pd.read_csv(users_csv)),
                "transactions_count": len(pd.read_csv(tx_csv)),
                "loans_count": len(pd.read_csv(loans_csv)),
                "users_columns": list(users_df.columns),
                "tx_columns": list(tx_df.columns),
                "loans_columns": list(loans_df.columns)
            }
            
            self.agents_status['system'] = {
                'status': 'initialized',
                'timestamp': datetime.now().isoformat(),
                'data_info': data_info
            }
            
            logger.info("System initialized successfully")
            return {
                'status': 'success',
                'message': 'System initialized successfully',
                'data_info': data_info
            }
            
        except Exception as e:
            logger.error(f"Error initializing system: {e}")
            self.agents_status['system'] = {
                'status': 'error',
                'timestamp': datetime.now().isoformat(),
                'error': str(e)
            }
            raise
    
    async def run_health_checks(self) -> Dict[str, Any]:
        """
        Perform comprehensive health checks on the system and all agents.
        
        Returns:
            Dictionary containing health check results
        """
        logger.info("Running system health checks...")
        
        health_report = {
            'timestamp': datetime.now().isoformat(),
            'system_health': {},
            'agent_health': {},
            'performance_metrics': {}
        }
        
        # System-level health checks
        health_report['system_health'] = await self._check_system_health()
        
        # Agent-level health checks
        health_report['agent_health'] = await self._check_agent_health()
        
        # Performance metrics
        health_report['performance_metrics'] = await self._collect_performance_metrics()
        
        # Update orchestrator's view of system status
        overall_status = 'healthy' if all([
            health_report['system_health']['status'] == 'healthy',
            health_report['agent_health']['status'] == 'healthy'
        ]) else 'degraded'
        
        self.agents_status['orchestrator'] = {
            'status': overall_status,
            'last_health_check': datetime.now().isoformat(),
            'health_report': health_report
        }
        
        logger.info(f"Health checks completed. Overall status: {overall_status}")
        return health_report
    
    async def _check_system_health(self) -> Dict[str, Any]:
        """Check system-level health indicators."""
        try:
            # Disk space check
            disk = psutil.disk_usage('/')
            disk_usage_percent = (disk.used / disk.total) * 100
            
            # Memory check
            memory = psutil.virtual_memory()
            
            # CPU check
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # File system checks
            data_dir = os.getenv("DATA_DIR", "data")
            report_dir = os.getenv("REPORT_DIR", "reports")
            
            system_health = {
                'status': 'healthy',
                'checks': {
                    'disk_usage': {
                        'percent_used': round(disk_usage_percent, 2),
                        'status': 'healthy' if disk_usage_percent < 85 else 'warning' if disk_usage_percent < 95 else 'critical'
                    },
                    'memory_usage': {
                        'percent_used': round(memory.percent, 2),
                        'available_gb': round(memory.available / (1024**3), 2),
                        'status': 'healthy' if memory.percent < 80 else 'warning' if memory.percent < 90 else 'critical'
                    },
                    'cpu_usage': {
                        'percent_used': round(cpu_percent, 2),
                        'status': 'healthy' if cpu_percent < 70 else 'warning' if cpu_percent < 85 else 'critical'
                    },
                    'directories': {
                        'data_dir_exists': os.path.exists(data_dir),
                        'report_dir_exists': os.path.exists(report_dir),
                        'status': 'healthy' if os.path.exists(data_dir) and os.path.exists(report_dir) else 'critical'
                    }
                }
            }
            
            # Determine overall system status
            check_statuses = [check['status'] for check in system_health['checks'].values()]
            if 'critical' in check_statuses:
                system_health['status'] = 'critical'
            elif 'warning' in check_statuses:
                system_health['status'] = 'degraded'
                
            return system_health
            
        except Exception as e:
            logger.error(f"Error in system health check: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def _check_agent_health(self) -> Dict[str, Any]:
        """Check the health of individual agents."""
        try:
            agent_health = {
                'status': 'healthy',
                'agents': {}
            }
            
            # Check if required agent modules can be imported
            agents_to_check = [
                'data_agent', 'mts_score', 'credit_score', 
                'risk_agent', 'loan_agent', 'notifier', 'smart_coach'
            ]
            
            for agent_name in agents_to_check:
                try:
                    __import__(f'src.agents.{agent_name}')
                    agent_health['agents'][agent_name] = {
                        'status': 'healthy',
                        'last_checked': datetime.now().isoformat()
                    }
                except ImportError as e:
                    agent_health['agents'][agent_name] = {
                        'status': 'error',
                        'error': str(e),
                        'last_checked': datetime.now().isoformat()
                    }
                    agent_health['status'] = 'degraded'
                    
            return agent_health
            
        except Exception as e:
            logger.error(f"Error in agent health check: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def _collect_performance_metrics(self) -> Dict[str, Any]:
        """Collect system performance metrics."""
        try:
            # Process metrics
            current_process = psutil.Process(os.getpid())
            process_memory = current_process.memory_info()
            
            # Network metrics
            net_io = psutil.net_io_counters()
            
            return {
                'process': {
                    'cpu_percent': current_process.cpu_percent(),
                    'memory_mb': round(process_memory.rss / (1024 * 1024), 2),
                    'memory_percent': round(current_process.memory_percent(), 2)
                },
                'network': {
                    'bytes_sent': net_io.bytes_sent,
                    'bytes_recv': net_io.bytes_recv
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error collecting performance metrics: {e}")
            return {
                'error': str(e)
            }
    
    async def orchestrate_user_workflow(self, user_id: str, users_df: pd.DataFrame, 
                                      tx_df: pd.DataFrame, loans_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Orchestrate the complete workflow for a user through all agents.
        
        Args:
            user_id: The ID of the user
            users_df: DataFrame containing all users data
            tx_df: DataFrame containing all transactions data
            loans_df: DataFrame containing all loans data
            
        Returns:
            Dictionary containing the orchestrated workflow results
        """
        workflow_start_time = time.time()
        workflow_id = f"wf_{int(workflow_start_time)}"
        
        logger.info(f"Starting orchestrated workflow {workflow_id} for user {user_id}")
        
        workflow_result = {
            'workflow_id': workflow_id,
            'user_id': user_id,
            'started_at': datetime.now().isoformat(),
            'steps': {},
            'status': 'in_progress'
        }
        
        try:
            # Step 1: Collect user data using DataAgent
            step_start = time.time()
            logger.info(f"Workflow {workflow_id}: Step 1 - Collecting user data")
            
            from src.agents.data_agent import DataAgent
            data_agent = DataAgent()
            user_data = data_agent.collect_user_data(user_id, users_df, tx_df, loans_df)
            
            workflow_result['steps']['data_collection'] = {
                'status': 'completed',
                'duration_seconds': round(time.time() - step_start, 2),
                'result': 'success'
            }
            
            # Step 2: Generate smart coaching using SmartCoach
            step_start = time.time()
            logger.info(f"Workflow {workflow_id}: Step 2 - Generating smart coaching")
            
            from src.agents.smart_coach import SmartCoach
            smart_coach = SmartCoach()
            coaching = smart_coach.process_user_data(user_data)
            
            workflow_result['steps']['smart_coaching'] = {
                'status': 'completed',
                'duration_seconds': round(time.time() - step_start, 2),
                'result': 'success'
            }
            
            # Compile final result
            workflow_result.update({
                'user_data': user_data,
                'coaching': coaching,
                'status': 'completed',
                'completed_at': datetime.now().isoformat(),
                'total_duration_seconds': round(time.time() - workflow_start_time, 2)
            })
            
            # Record workflow in history
            self.workflow_history.append(workflow_result)
            
            logger.info(f"Workflow {workflow_id} completed successfully in {workflow_result['total_duration_seconds']} seconds")
            return workflow_result
            
        except Exception as e:
            logger.error(f"Error in orchestrated workflow {workflow_id}: {e}")
            workflow_result.update({
                'status': 'failed',
                'error': str(e),
                'completed_at': datetime.now().isoformat(),
                'total_duration_seconds': round(time.time() - workflow_start_time, 2)
            })
            
            self.workflow_history.append(workflow_result)
            raise
    
    async def monitor_system_continuously(self):
        """
        Continuously monitor system health at regular intervals.
        This method should be run as a background task.
        """
        logger.info("Starting continuous system monitoring")
        self.is_running = True
        
        while self.is_running:
            try:
                # Run health checks
                health_report = await self.run_health_checks()
                
                # Log any issues
                if health_report['system_health']['status'] != 'healthy':
                    logger.warning(f"System health issue detected: {health_report['system_health']}")
                
                if health_report['agent_health']['status'] != 'healthy':
                    logger.warning(f"Agent health issue detected: {health_report['agent_health']}")
                
                # Wait before next check
                await asyncio.sleep(self.health_check_interval)
                
            except Exception as e:
                logger.error(f"Error in continuous monitoring: {e}")
                await asyncio.sleep(self.health_check_interval)
    
    def stop_monitoring(self):
        """Stop the continuous monitoring."""
        logger.info("Stopping continuous system monitoring")
        self.is_running = False
    
    async def get_system_status(self) -> Dict[str, Any]:
        """
        Get current system status including agent statuses and recent workflows.
        
        Returns:
            Dictionary containing current system status
        """
        # Run a quick health check
        health_report = await self.run_health_checks()
        
        return {
            'orchestrator_status': self.agents_status.get('orchestrator', {}),
            'system_health': health_report,
            'recent_workflows': self.workflow_history[-10:] if self.workflow_history else [],  # Last 10 workflows
            'agent_status': self.agents_status,
            'timestamp': datetime.now().isoformat()
        }
    
    async def cleanup_old_workflows(self, max_age_hours: int = 24):
        """
        Clean up old workflow records to prevent memory buildup.
        
        Args:
            max_age_hours: Maximum age of workflow records to keep in hours
        """
        cutoff_time = time.time() - (max_age_hours * 3600)
        initial_count = len(self.workflow_history)
        
        self.workflow_history = [
            wf for wf in self.workflow_history 
            if datetime.fromisoformat(wf['started_at']).timestamp() > cutoff_time
        ]
        
        cleaned_count = initial_count - len(self.workflow_history)
        logger.info(f"Cleaned up {cleaned_count} old workflow records")

# Convenience functions for easy usage
async def initialize_orchestrator(users_csv: str = "data/users.csv", 
                                 tx_csv: str = "data/transactions.csv", 
                                 loans_csv: str = "data/loans.csv") -> Orchestrator:
    """
    Initialize and return an orchestrator instance.
    
    Args:
        users_csv: Path to users CSV file
        tx_csv: Path to transactions CSV file
        loans_csv: Path to loans CSV file
        
    Returns:
        Initialized Orchestrator instance
    """
    orchestrator = Orchestrator()
    await orchestrator.initialize_system(users_csv, tx_csv, loans_csv)
    return orchestrator

async def run_orchestrated_workflow(orchestrator: Orchestrator, user_id: str, 
                                   users_df: pd.DataFrame, tx_df: pd.DataFrame, 
                                   loans_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Run an orchestrated workflow for a user.
    
    Args:
        orchestrator: Orchestrator instance
        user_id: The ID of the user
        users_df: DataFrame containing all users data
        tx_df: DataFrame containing all transactions data
        loans_df: DataFrame containing all loans data
        
    Returns:
        Dictionary containing the orchestrated workflow results
    """
    return await orchestrator.orchestrate_user_workflow(user_id, users_df, tx_df, loans_df)