"""CLI interface for Hotel Room Service Agent."""
import sys
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from typing import Optional
import logging

from .agent.graph import HotelRoomServiceAgent
from .utils.logger import setup_logger

logger = setup_logger(__name__)
console = Console()


class HotelRoomServiceCLI:
    """Command-line interface for hotel room service agent."""
    
    def __init__(self):
        """Initialize CLI and agent."""
        try:
            console.print("[bold green]Initializing Hotel Room Service Agent...[/bold green]")
            self.agent = HotelRoomServiceAgent()
            console.print("[bold green]✓ Agent initialized successfully![/bold green]\n")
        except Exception as e:
            console.print(f"[bold red]Error initializing agent: {e}[/bold red]")
            logger.error(f"Failed to initialize agent: {e}")
            sys.exit(1)
    
    def display_welcome(self):
        """Display welcome message."""
        welcome_text = """
        [bold cyan]🏨 Hotel Room Service Agent[/bold cyan]
        
        Welcome! I'm here to help you with your room service order.
        You can:
        • Order food items from our menu
        • Ask questions about menu items
        • Modify or cancel orders
        • Get recommendations
        
        Type 'help' for commands or 'exit' to quit.
        """
        console.print(Panel(welcome_text, title="Welcome", border_style="cyan"))
    
    def display_help(self):
        """Display help information."""
        help_table = Table(title="Available Commands")
        help_table.add_column("Command", style="cyan")
        help_table.add_column("Description", style="white")
        
        help_table.add_row("help", "Show this help message")
        help_table.add_row("menu", "View available menu items")
        help_table.add_row("orders", "View your order history")
        help_table.add_row("clear", "Clear the screen")
        help_table.add_row("exit", "Exit the application")
        
        console.print(help_table)
        console.print("\n[dim]You can also just type your order naturally![/dim]\n")
    
    def show_menu(self, guest_id: str):
        """Display menu items."""
        try:
            menu_items = self.agent.db.get_menu_items()
            
            if not menu_items:
                console.print("[yellow]No menu items available.[/yellow]")
                return
            
            table = Table(title="Menu")
            table.add_column("Item ID", style="cyan")
            table.add_column("Name", style="white")
            table.add_column("Price", style="green")
            table.add_column("Type", style="yellow")
            table.add_column("Description", style="dim")
            
            for item in menu_items:
                table.add_row(
                    item.get("item_id", ""),
                    item.get("name", ""),
                    f"${item.get('price', 0):.2f}",
                    item.get("meal_type", ""),
                    item.get("description", "")[:50] + "..."
                )
            
            console.print(table)
            console.print()
        except Exception as e:
            console.print(f"[red]Error fetching menu: {e}[/red]")
            logger.error(f"Error showing menu: {e}")
    
    def show_orders(self, guest_id: str):
        """Display guest order history."""
        try:
            orders = self.agent.db.get_guest_orders(guest_id)
            
            if not orders:
                console.print("[yellow]No orders found.[/yellow]\n")
                return
            
            table = Table(title="Order History")
            table.add_column("Order ID", style="cyan")
            table.add_column("Total", style="green")
            table.add_column("Status", style="yellow")
            table.add_column("Date", style="dim")
            
            for order in orders[:10]:  # Show last 10 orders
                date_str = order.get("created_at", "").strftime("%Y-%m-%d %H:%M") if hasattr(order.get("created_at"), 'strftime') else str(order.get("created_at", ""))
                table.add_row(
                    order.get("order_id", ""),
                    f"${order.get('total_amount', 0):.2f}",
                    order.get("status", ""),
                    date_str
                )
            
            console.print(table)
            console.print()
        except Exception as e:
            console.print(f"[red]Error fetching orders: {e}[/red]")
            logger.error(f"Error showing orders: {e}")
    
    def run(self, guest_id: Optional[str] = None, guest_name: Optional[str] = None):
        """Run the CLI interface."""
        # Get guest information
        if not guest_id:
            guest_id = Prompt.ask("[cyan]Enter your Guest ID[/cyan]", default="GUEST001")
        
        if not guest_name:
            guest_name = Prompt.ask("[cyan]Enter your name[/cyan]", default="Guest")
        
        # Ensure guest profile exists
        guest_profile = self.agent.db.get_guest_profile(guest_id)
        if not guest_profile:
            self.agent.db.create_guest_profile({
                "guest_id": guest_id,
                "name": guest_name,
                "room_number": "101",
                "dietary_preferences": [],
                "allergies": [],
                "preferences": {}
            })
            console.print(f"[green]✓ Created profile for {guest_name}[/green]\n")
        
        self.display_welcome()
        
        session_id = None
        
        # Main conversation loop
        while True:
            try:
                user_input = Prompt.ask(f"\n[bold cyan]{guest_name}[/bold cyan]")
                
                if not user_input.strip():
                    continue
                
                # Handle commands
                if user_input.lower() == "exit":
                    console.print("[yellow]Thank you for using Hotel Room Service. Goodbye![/yellow]")
                    break
                elif user_input.lower() == "help":
                    self.display_help()
                    continue
                elif user_input.lower() == "menu":
                    self.show_menu(guest_id)
                    continue
                elif user_input.lower() == "orders":
                    self.show_orders(guest_id)
                    continue
                elif user_input.lower() == "clear":
                    console.clear()
                    self.display_welcome()
                    continue
                
                # Process message with agent
                console.print("[dim]Processing your request...[/dim]")
                result = self.agent.process_message(user_input, guest_id, session_id)
                
                session_id = result.get("session_id")
                
                # Display agent response
                response = result.get("response", "")
                console.print(Panel(
                    response,
                    title="[bold green]Agent[/bold green]",
                    border_style="green"
                ))
                
                # Show order confirmation if order was created
                if result.get("order_created"):
                    console.print(f"[bold green]✓ Order created: {result.get('order_id')}[/bold green]")
                    console.print(f"[green]Total: ${result.get('order_total', 0):.2f}[/green]\n")
                
            except KeyboardInterrupt:
                console.print("\n[yellow]Interrupted. Type 'exit' to quit.[/yellow]")
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
                logger.error(f"Error in CLI: {e}")
        
        # Cleanup
        self.agent.close()