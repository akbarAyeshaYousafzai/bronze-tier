"""
File System Watcher Module

Monitors a drop folder for new files and creates action files
in the Obsidian vault's /Needs_Action folder.

This is the Bronze Tier watcher implementation - simple, reliable,
and doesn't require external API credentials.
"""

import argparse
import shutil
import time
from pathlib import Path
from typing import List, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

from base_watcher import BaseWatcher


class FileDropItem:
    """Represents a file that was dropped for processing."""
    
    def __init__(self, source_path: Path):
        self.source_path = source_path
        self.name = source_path.name
        self.size = source_path.stat().st_size
        self.created = source_path.stat().st_ctime


class DropFolderHandler(FileSystemEventHandler):
    """
    Handles file system events for the drop folder.
    
    When a new file is created in the drop folder, creates
    a corresponding action file in the vault's Needs_Action folder.
    """
    
    def __init__(self, watcher: 'FilesystemWatcher'):
        """
        Initialize the handler.
        
        Args:
            watcher: The parent FilesystemWatcher instance
        """
        super().__init__()
        self.watcher = watcher
        
    def on_created(self, event) -> None:
        """
        Handle file creation events.
        
        Args:
            event: The file system event
        """
        if event.is_directory:
            return
            
        source_path = Path(event.src_path)
        
        # Skip hidden files and temporary files
        if source_path.name.startswith('.') or source_path.suffix == '.tmp':
            return
            
        self.watcher.process_new_file(source_path)


class FilesystemWatcher(BaseWatcher):
    """
    Watches a drop folder for new files and creates action files.
    
    Files dropped in the monitored folder are copied to the vault
    and an action file is created in /Needs_Action.
    """
    
    def __init__(self, vault_path: str, drop_folder: Optional[str] = None, 
                 check_interval: int = 5):
        """
        Initialize the filesystem watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            drop_folder: Path to the folder to monitor (defaults to vault/Inbox)
            check_interval: How often to check for updates (in seconds)
        """
        super().__init__(vault_path, check_interval)
        
        # Set up drop folder
        if drop_folder:
            self.drop_folder = Path(drop_folder)
        else:
            self.drop_folder = self.vault_path / 'Inbox'
            
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Set up file storage folder
        self.files_folder = self.vault_path / 'Files'
        self.files_folder.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f'Drop folder: {self.drop_folder}')
        
    def check_for_updates(self) -> List[FileDropItem]:
        """
        Check for new files in the drop folder.
        
        Note: This method is called by the base class but the actual
        file detection is handled by the watchdog event handler.
        This is a placeholder to satisfy the abstract method.
        
        Returns:
            Empty list (events are handled asynchronously)
        """
        return []
    
    def process_new_file(self, source_path: Path) -> Optional[Path]:
        """
        Process a newly dropped file.
        
        Args:
            source_path: Path to the new file
            
        Returns:
            Path to the created action file, or None if failed
        """
        try:
            # Create unique ID for this file
            file_id = f"{source_path.stem}_{int(source_path.stat().st_ctime)}"
            
            # Copy file to vault's Files folder
            dest_path = self.files_folder / source_path.name
            
            # Handle duplicate names
            counter = 1
            while dest_path.exists():
                stem = source_path.stem
                suffix = source_path.suffix
                dest_path = self.files_folder / f"{stem}_{counter}{suffix}"
                counter += 1
            
            shutil.copy2(source_path, dest_path)
            self.logger.info(f'Copied file to vault: {dest_path.name}')
            
            # Create action file
            return self.create_action_file(FileDropItem(dest_path))
            
        except Exception as e:
            self.logger.error(f'Error processing file {source_path}: {e}', exc_info=True)
            return None
    
    def create_action_file(self, item: FileDropItem) -> Optional[Path]:
        """
        Create a .md action file in the Needs_Action folder.
        
        Args:
            item: The file drop item to create an action file for
            
        Returns:
            Path to the created file, or None if creation failed
        """
        try:
            # Generate unique filename
            file_id = f"FILE_{item.name.replace(' ', '_')}_{int(item.created)}"
            filepath = self.needs_action / f"{file_id}.md"
            
            # Handle duplicates
            counter = 1
            while filepath.exists():
                filepath = self.needs_action / f"{file_id}_{counter}.md"
                counter += 1
            
            # Create content
            frontmatter = self.generate_frontmatter(
                item_type='file_drop',
                original_name=item.name,
                file_path=str(item.source_path),
                file_size=item.size
            )
            
            content = f"""{frontmatter}

# File Drop for Processing

## File Details
- **Original Name:** {item.name}
- **Size:** {self._format_size(item.size)}
- **Location:** `{item.source_path}`

## Suggested Actions
- [ ] Review file contents
- [ ] Process according to file type
- [ ] Move to /Done when complete

## Notes
```
Add any notes about processing this file here
```

---
*Created by Filesystem Watcher*
"""
            
            filepath.write_text(content, encoding='utf-8')
            self.logger.info(f'Created action file: {filepath.name}')
            return filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}', exc_info=True)
            return None
    
    def _format_size(self, size_bytes: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted size string
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"
    
    def run(self) -> None:
        """
        Run the filesystem watcher with watchdog observer.
        
        Overrides base class to use event-driven monitoring instead
        of polling.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Drop folder: {self.drop_folder}')
        
        # Set up watchdog observer
        event_handler = DropFolderHandler(self)
        observer = Observer()
        observer.schedule(event_handler, str(self.drop_folder), recursive=False)
        observer.start()
        
        self.logger.info(f'Watching for new files in {self.drop_folder}')
        
        try:
            while True:
                # Check if observer is still running
                if not observer.is_alive():
                    self.logger.error('Observer thread died, restarting...')
                    observer.stop()
                    observer.join(timeout=5)
                    observer = Observer()
                    observer.schedule(event_handler, str(self.drop_folder), recursive=False)
                    observer.start()
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
            observer.stop()
        except Exception as e:
            self.logger.error(f'Fatal error: {e}', exc_info=True)
            observer.stop()
            raise
        finally:
            observer.join()
            self.logger.info('Observer stopped')


def main():
    """Main entry point for the filesystem watcher."""
    parser = argparse.ArgumentParser(
        description='File System Watcher for AI Employee'
    )
    parser.add_argument(
        '--vault-path',
        type=str,
        default='..',
        help='Path to the Obsidian vault root directory (default: ..)'
    )
    parser.add_argument(
        '--drop-folder',
        type=str,
        default=None,
        help='Path to the folder to monitor (defaults to vault/Inbox)'
    )
    parser.add_argument(
        '--check-interval',
        type=int,
        default=5,
        help='How often to check for updates (in seconds)'
    )

    args = parser.parse_args()

    watcher = FilesystemWatcher(
        vault_path=args.vault_path,
        drop_folder=args.drop_folder,
        check_interval=args.check_interval
    )
    watcher.run()


if __name__ == '__main__':
    main()
