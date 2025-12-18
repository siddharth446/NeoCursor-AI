"""
Code Execution Service for safely executing user code
"""
import subprocess
import tempfile
import os
from typing import Dict, Any, Optional
import docker

class CodeExecutionService:
    """Service for safely executing code in isolated environments"""
    
    def __init__(self):
        """Initialize the code execution service"""
        self.docker_client = None
        try:
            self.docker_client = docker.from_env()
        except Exception as e:
            print(f"Warning: Docker not available for code execution: {str(e)}")
    
    def execute_python_code(self, code: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Execute Python code safely
        
        Args:
            code: Python code to execute
            timeout: Execution timeout in seconds
            
        Returns:
            Dictionary with execution results
        """
        try:
            # Create a temporary file with the code
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            try:
                # Execute the code with timeout
                result = subprocess.run(
                    ['python', temp_file],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd=os.path.dirname(temp_file)
                )
                
                return {
                    'success': True,
                    'stdout': result.stdout,
                    'stderr': result.stderr,
                    'return_code': result.returncode
                }
            except subprocess.TimeoutExpired:
                return {
                    'success': False,
                    'error': f'Code execution timed out after {timeout} seconds'
                }
            finally:
                # Clean up the temporary file
                os.unlink(temp_file)
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Error executing code: {str(e)}'
            }
    
    def execute_in_docker(self, code: str, language: str = 'python', timeout: int = 30) -> Dict[str, Any]:
        """
        Execute code in a Docker container for better isolation
        
        Args:
            code: Code to execute
            language: Programming language
            timeout: Execution timeout in seconds
            
        Returns:
            Dictionary with execution results
        """
        if not self.docker_client:
            return {
                'success': False,
                'error': 'Docker not available for code execution'
            }
            
        try:
            # Select appropriate Docker image based on language
            image_map = {
                'python': 'python:3.11-alpine',
                'javascript': 'node:alpine',
                'bash': 'alpine:latest'
            }
            
            image = image_map.get(language, 'python:3.11-alpine')
            
            # Create container and execute code
            container = self.docker_client.containers.run(
                image,
                f'echo "{code}" | python',
                detach=True,
                remove=True,
                network_disabled=True,  # Disable network for security
                mem_limit='128m',  # Limit memory
                cpu_quota=50000,  # Limit CPU
                timeout=timeout
            )
            
            # Wait for container to finish
            result = container.wait()
            
            # Get output
            output = container.logs().decode('utf-8')
            
            return {
                'success': True,
                'stdout': output,
                'return_code': result['StatusCode']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Error executing code in Docker: {str(e)}'
            }

# Global instance
code_execution_service = CodeExecutionService()