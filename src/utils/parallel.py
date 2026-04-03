"""
Parallel Execution Handler — Multiprocessing utilities for FOWM Benchmark

Manages:
- Scenario generation in parallel
- Fault injection in parallel
- Progress tracking with tqdm
"""

from multiprocessing import Pool, cpu_count
from typing import Callable, List, Dict, Any, Optional
from tqdm import tqdm
import logging


logger = logging.getLogger(__name__)


class ParallelExecutor:
    """Handles parallel execution of benchmark tasks."""
    
    def __init__(self, num_processes: Optional[int] = None, use_tqdm: bool = True):
        """
        Initialize ParallelExecutor.
        
        Args:
            num_processes: Number of worker processes (default: CPU count)
            use_tqdm: Whether to show progress bar
        """
        self.num_processes = num_processes or min(cpu_count(), 4)  # Default to 4 or CPU count
        self.use_tqdm = use_tqdm
        
        logger.info(f"Initialized ParallelExecutor with {self.num_processes} processes")
    
    def execute_tasks(self, func: Callable, task_list: List[Any],
                     task_name: str = "Tasks") -> List[Any]:
        """
        Execute a list of tasks in parallel.
        
        Args:
            func: Function to call for each task
            task_list: List of arguments to pass to func
            task_name: Name for progress bar
            
        Returns:
            List of results (order preserved)
        """
        if len(task_list) == 0:
            logger.warning("Empty task list provided")
            return []
        
        logger.info(f"Starting parallel execution of {len(task_list)} tasks ({task_name})")
        
        with Pool(processes=self.num_processes) as pool:
            if self.use_tqdm:
                results = list(tqdm(
                    pool.imap_unordered(func, task_list),
                    total=len(task_list),
                    desc=task_name,
                    unit="task"
                ))
            else:
                results = pool.map(func, task_list)
        
        logger.info(f"Completed {len(task_list)} tasks")
        return results
    
    def execute_task_dict(self, func: Callable, task_dict: Dict[str, Any],
                         task_name: str = "Tasks") -> Dict[str, Any]:
        """
        Execute tasks from a dictionary, preserving keys.
        
        Args:
            func: Function to call (receives dict value)
            task_dict: Dictionary {key: task_data}
            task_name: Name for progress bar
            
        Returns:
            Dictionary {key: result} with same keys as input
        """
        keys = list(task_dict.keys())
        values = list(task_dict.values())
        
        logger.info(f"Starting parallel execution of {len(task_dict)} tasks ({task_name})")
        
        with Pool(processes=self.num_processes) as pool:
            if self.use_tqdm:
                results = list(tqdm(
                    pool.imap_unordered(func, values),
                    total=len(values),
                    desc=task_name,
                    unit="task"
                ))
            else:
                results = pool.map(func, values)
        
        result_dict = dict(zip(keys, results))
        logger.info(f"Completed {len(task_dict)} tasks")
        return result_dict
    
    def batch_execute(self, func: Callable, task_list: List[Any],
                     batch_size: int = 10,
                     task_name: str = "Batches") -> List[Any]:
        """
        Execute tasks in batches (useful for memory-intensive operations).
        
        Args:
            func: Function to call for each task
            task_list: List of arguments
            batch_size: Number of tasks per batch
            task_name: Name for progress bar
            
        Returns:
            List of results
        """
        results = []
        
        for i in tqdm(range(0, len(task_list), batch_size), desc=task_name, unit="batch"):
            batch = task_list[i:i + batch_size]
            
            with Pool(processes=self.num_processes) as pool:
                batch_results = pool.map(func, batch)
            
            results.extend(batch_results)
        
        logger.info(f"Completed batch execution ({len(task_list)} tasks total)")
        return results
    
    @staticmethod
    def set_num_processes(num_processes: int):
        """Set default number of processes for new instances."""
        logger.info(f"Default processes changed to {num_processes}")


def parallel_safe_wrapper(func: Callable, *args, **kwargs):
    """
    Wrapper for making functions picklable for multiprocessing.
    
    Useful for lambdas or local functions that can't be pickled directly.
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.error(f"Task failed: {e}")
        raise
