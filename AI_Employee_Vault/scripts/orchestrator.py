"""
Orchestrator Module

Master process for the AI Employee system. Monitors folders for action files,
triggers Qwen Code to process them, and manages the overall workflow.

The orchestrator is the "brain stem" that coordinates between watchers,
Qwen Code, and the Obsidian vault.
"""

import argparse
import logging
import subprocess
import shutil
import time
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.
    
    Responsibilities:
    - Monitor /Needs_Action folder for new items
    - Trigger Claude Code to process items
    - Move completed items to /Done
    - Update Dashboard.md with activity
    - Manage approval workflow
    """
    
    def __init__(self, vault_path: str, check_interval: int = 30,
                 auto_process: bool = False):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            check_interval: How often to check for work (in seconds)
            auto_process: Whether to automatically trigger Claude processing
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        self.auto_process = auto_process
        
        # Set up folder paths
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.plans = self.vault_path / 'Plans'
        self.logs = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure all directories exist
        for folder in [self.needs_action, self.done, self.pending_approval,
                       self.approved, self.rejected, self.plans, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self._setup_logging()
        
        # Track processed files to avoid duplicates
        self.processed_files: set = set()
        
        self.logger.info(f'Orchestrator initialized')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Auto-process: {self.auto_process}')
        
    def _setup_logging(self) -> None:
        """Set up logging to file and console."""
        log_file = self.logs / f'orchestrator_{datetime.now().strftime("%Y-%m-%d")}.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('Orchestrator')
        
    def check_needs_action(self) -> List[Path]:
        """
        Check for new items in /Needs_Action folder.
        
        Returns:
            List of new action files to process
        """
        try:
            action_files = list(self.needs_action.glob('*.md'))
            new_files = [
                f for f in action_files 
                if f not in self.processed_files
            ]
            
            if new_files:
                self.logger.info(f'Found {len(new_files)} new action file(s)')
                
            return new_files
            
        except Exception as e:
            self.logger.error(f'Error checking Needs_Action: {e}', exc_info=True)
            return []
    
    def check_pending_approvals(self) -> List[Path]:
        """
        Check for items in /Pending_Approval that need human review.
        
        Returns:
            List of pending approval files
        """
        try:
            return list(self.pending_approval.glob('*.md'))
        except Exception as e:
            self.logger.error(f'Error checking Pending_Approval: {e}', exc_info=True)
            return []
    
    def check_approved(self) -> List[Path]:
        """
        Check for approved items ready for action.
        
        Returns:
            List of approved files
        """
        try:
            return list(self.approved.glob('*.md'))
        except Exception as e:
            self.logger.error(f'Error checking Approved: {e}', exc_info=True)
            return []
    
    def trigger_qwen(self, action_files: List[Path]) -> bool:
        """
        Trigger Qwen Code to process action files.

        Args:
            action_files: List of action files to process

        Returns:
            True if Qwen was successfully triggered, False otherwise
        """
        if not action_files:
            return False

        try:
            # Create a prompt for Qwen
            file_list = "\n".join([f"- {f.name}" for f in action_files])

            prompt = f"""Process the following action files from /Needs_Action:

{file_list}

For each file:
1. Read and understand the requested action
2. Check Company_Handbook.md for rules and guidelines
3. Create a plan in /Plans/ if multiple steps are needed
4. Execute the action or create an approval request if needed
5. Move completed items to /Done/
6. Update Dashboard.md with activity

Remember to follow the Rules of Engagement in Company_Handbook.md.
"""

            # In auto_process mode, we would call Qwen Code here
            # For now, we log that processing is needed
            self.logger.info(f'Qwen processing needed for: {file_list}')

            if self.auto_process:
                # Launch Qwen Code with the prompt
                # Note: This requires Qwen Code to be installed and configured
                try:
                    result = subprocess.run(
                        ['qwen', '--prompt', prompt],
                        cwd=str(self.vault_path),
                        capture_output=True,
                        text=True,
                        timeout=300  # 5 minute timeout
                    )
                    
                    if result.returncode == 0:
                        self.logger.info('Qwen processing completed successfully')
                        return True
                    else:
                        self.logger.error(f'Qwen error: {result.stderr}')
                        return False

                except subprocess.TimeoutExpired:
                    self.logger.error('Qwen processing timed out')
                    return False
                except FileNotFoundError:
                    self.logger.error('Qwen Code not found. Make sure Qwen Code is installed and in PATH.')
                    return False

            return True

        except Exception as e:
            self.logger.error(f'Error triggering Qwen: {e}', exc_info=True)
            return False
    
    def process_approved_items(self, approved_files: List[Path]) -> int:
        """
        Process approved items (execute actions that were approved).
        
        Args:
            approved_files: List of approved action files
            
        Returns:
            Number of items processed
        """
        processed = 0
        
        for approval_file in approved_files:
            try:
                content = approval_file.read_text(encoding='utf-8')
                
                # Parse the approval file to determine what action to take
                # This is a simplified implementation - full version would
                # parse YAML frontmatter and execute appropriate actions
                
                self.logger.info(f'Processing approved item: {approval_file.name}')
                
                # Move to Done after processing
                dest = self.done / approval_file.name
                shutil.move(str(approval_file), str(dest))
                
                self.log_action('approval_processed', approval_file.name)
                processed += 1
                
            except Exception as e:
                self.logger.error(f'Error processing approved item {approval_file}: {e}', exc_info=True)
        
        return processed
    
    def update_dashboard(self) -> bool:
        """
        Update the Dashboard.md with current status.
        
        Returns:
            True if update was successful
        """
        try:
            if not self.dashboard.exists():
                self.logger.warning('Dashboard.md not found, creating...')
                self._create_default_dashboard()
                return True
            
            # Count items in each folder
            needs_action_count = len(list(self.needs_action.glob('*.md')))
            pending_approval_count = len(list(self.pending_approval.glob('*.md')))
            done_today = len([
                f for f in self.done.glob('*.md')
                if datetime.fromtimestamp(f.stat().st_mtime).date() == datetime.now().date()
            ])
            
            # Read current dashboard
            content = self.dashboard.read_text(encoding='utf-8')
            
            # Update counts (simplified - would need proper parsing for production)
            if 'Pending Actions' in content:
                # Update the pending actions count
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if '| **Pending Actions**' in line:
                        lines[i] = f'| **Pending Actions** | {needs_action_count} | {"✅ Clear" if needs_action_count == 0 else "⚠️ Action Needed"} |'
                    elif '| **Pending Approvals**' in line:
                        lines[i] = f'| **Pending Approvals** | {pending_approval_count} | {"✅ Clear" if pending_approval_count == 0 else "⚠️ Review Needed"} |'
                    elif '| **Tasks Completed Today**' in line:
                        lines[i] = f'| **Tasks Completed Today** | {done_today} | - |'
                
                content = '\n'.join(lines)
                self.dashboard.write_text(content, encoding='utf-8')
                
            # Update last_updated timestamp
            content = content.replace(
                'last_updated: ', 
                f'last_updated: {datetime.now().isoformat()}\n# '
            ).replace('\n# last_updated:', '\nlast_updated:')
            
            self.logger.info('Dashboard updated')
            return True
            
        except Exception as e:
            self.logger.error(f'Error updating dashboard: {e}', exc_info=True)
            return False
    
    def _create_default_dashboard(self) -> None:
        """Create a default Dashboard.md file."""
        content = f"""---
last_updated: {datetime.now().isoformat()}
status: active
---

# 🎯 AI Employee Dashboard

## 📊 Executive Summary

| Metric | Value | Status |
|--------|-------|--------|
| **Pending Actions** | 0 | ✅ Clear |
| **Pending Approvals** | 0 | ✅ Clear |
| **Tasks Completed Today** | 0 | - |

---

*Generated by AI Employee v0.1*
"""
        self.dashboard.write_text(content, encoding='utf-8')
    
    def log_action(self, action_type: str, details: str, status: str = 'success') -> None:
        """
        Log an action to the audit log.
        
        Args:
            action_type: Type of action taken
            details: Details about the action
            status: Status of the action (success, failure, etc.)
        """
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': action_type,
                'actor': 'orchestrator',
                'details': details,
                'status': status
            }
            
            # Append to daily log file
            log_file = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}.jsonl'
            
            with open(log_file, 'a', encoding='utf-8') as f:
                import json
                f.write(json.dumps(log_entry) + '\n')
                
        except Exception as e:
            self.logger.error(f'Error logging action: {e}', exc_info=True)
    
    def run(self) -> None:
        """
        Main run loop for the orchestrator.
        
        Continuously monitors folders and processes items.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        
        try:
            while True:
                try:
                    # Check for new action items
                    action_files = self.check_needs_action()
                    if action_files:
                        self.trigger_qwen(action_files)
                        # Mark as processed (Qwen will move them when done)
                        self.processed_files.update(action_files)

                    # Check for approved items
                    approved_files = self.check_approved()
                    if approved_files:
                        self.process_approved_items(approved_files)

                    # Update dashboard
                    self.update_dashboard()

                    time.sleep(self.check_interval)

                except Exception as e:
                    self.logger.error(f'Error in main loop: {e}', exc_info=True)
                    time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}', exc_info=True)
            raise


def main():
    """Main entry point for the orchestrator."""
    parser = argparse.ArgumentParser(
        description='AI Employee Orchestrator'
    )
    parser.add_argument(
        '--vault-path',
        type=str,
        default='..',
        help='Path to the Obsidian vault root directory (default: ..)'
    )
    parser.add_argument(
        '--check-interval',
        type=int,
        default=30,
        help='How often to check for work (in seconds)'
    )
    parser.add_argument(
        '--auto-process',
        action='store_true',
        help='Automatically trigger Claude Code processing'
    )

    args = parser.parse_args()

    orchestrator = Orchestrator(
        vault_path=args.vault_path,
        check_interval=args.check_interval,
        auto_process=args.auto_process
    )
    orchestrator.run()


if __name__ == '__main__':
    main()
