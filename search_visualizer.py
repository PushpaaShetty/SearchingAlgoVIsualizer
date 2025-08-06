

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import time
import threading
from typing import List, Tuple, Optional

class SearchVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Searching Algorithm Visualizer - Portfolio Project")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2c3e50')
        
        # Data and visualization variables
        self.data = []
        self.target = None
        self.current_step = 0
        self.animation_speed = 0.5
        self.is_searching = False
        
        # Colors for visualization
        self.colors = {
            'default': '#3498db',
            'current': '#e74c3c',
            'found': '#27ae60',
            'checked': '#f39c12',
            'target': '#9b59b6'
        }
        
        self.setup_ui()
        self.generate_random_data()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_label = tk.Label(
            self.root, 
            text="Searching Algorithm Visualizer", 
            font=('Arial', 20, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=10)
        
        # Control panel
        control_frame = tk.Frame(self.root, bg='#34495e', relief='raised', bd=2)
        control_frame.pack(fill='x', padx=10, pady=5)
        
        # Algorithm selection
        algo_frame = tk.Frame(control_frame, bg='#34495e')
        algo_frame.pack(side='left', padx=10, pady=10)
        
        tk.Label(algo_frame, text="Algorithm:", font=('Arial', 12), bg='#34495e', fg='white').pack()
        self.algorithm_var = tk.StringVar(value="Linear Search")
        self.algorithm_combo = ttk.Combobox(
            algo_frame, 
            textvariable=self.algorithm_var,
            values=["Linear Search", "Binary Search", "Jump Search", "Interpolation Search"],
            state="readonly",
            width=15
        )
        self.algorithm_combo.pack(pady=5)
        
        # Data controls
        data_frame = tk.Frame(control_frame, bg='#34495e')
        data_frame.pack(side='left', padx=10, pady=10)
        
        tk.Label(data_frame, text="Array Size:", font=('Arial', 12), bg='#34495e', fg='white').pack()
        self.size_var = tk.IntVar(value=20)
        size_scale = tk.Scale(
            data_frame, 
            from_=10, 
            to=50, 
            orient='horizontal',
            variable=self.size_var,
            bg='#34495e',
            fg='white',
            highlightbackground='#34495e'
        )
        size_scale.pack()
        
        # Target input
        target_frame = tk.Frame(control_frame, bg='#34495e')
        target_frame.pack(side='left', padx=10, pady=10)
        
        tk.Label(target_frame, text="Target Value:", font=('Arial', 12), bg='#34495e', fg='white').pack()
        self.target_var = tk.StringVar()
        target_entry = tk.Entry(target_frame, textvariable=self.target_var, width=10)
        target_entry.pack(pady=5)
        
        # Speed control
        speed_frame = tk.Frame(control_frame, bg='#34495e')
        speed_frame.pack(side='left', padx=10, pady=10)
        
        tk.Label(speed_frame, text="Speed:", font=('Arial', 12), bg='#34495e', fg='white').pack()
        self.speed_var = tk.DoubleVar(value=0.5)
        speed_scale = tk.Scale(
            speed_frame,
            from_=0.1,
            to=2.0,
            resolution=0.1,
            orient='horizontal',
            variable=self.speed_var,
            bg='#34495e',
            fg='white',
            highlightbackground='#34495e'
        )
        speed_scale.pack()
        
        # Control buttons
        button_frame = tk.Frame(control_frame, bg='#34495e')
        button_frame.pack(side='right', padx=10, pady=10)
        
        self.generate_btn = tk.Button(
            button_frame,
            text="Generate Data",
            command=self.generate_random_data,
            bg='#3498db',
            fg='white',
            font=('Arial', 10, 'bold'),
            width=12
        )
        self.generate_btn.pack(side='left', padx=2)
        
        self.search_btn = tk.Button(
            button_frame,
            text="Start Search",
            command=self.start_search,
            bg='#27ae60',
            fg='white',
            font=('Arial', 10, 'bold'),
            width=12
        )
        self.search_btn.pack(side='left', padx=2)
        
        self.reset_btn = tk.Button(
            button_frame,
            text="Reset",
            command=self.reset_visualization,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 10, 'bold'),
            width=12
        )
        self.reset_btn.pack(side='left', padx=2)
        
        # Visualization area
        self.setup_matplotlib()
        
        # Statistics panel
        self.setup_stats_panel()
        
    def setup_matplotlib(self):
        """Setup matplotlib figure for visualization"""
        self.fig, self.ax = plt.subplots(figsize=(12, 6))
        self.fig.patch.set_facecolor('#2c3e50')
        self.ax.set_facecolor('#34495e')
        
        # Customize plot appearance
        self.ax.tick_params(colors='white')
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['left'].set_color('white')
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        
        # Embed matplotlib in tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, self.root)
        self.canvas.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=10)
        
    def setup_stats_panel(self):
        """Setup statistics display panel"""
        stats_frame = tk.Frame(self.root, bg='#34495e', relief='raised', bd=2)
        stats_frame.pack(fill='x', padx=10, pady=5)
        
        self.stats_label = tk.Label(
            stats_frame,
            text="Ready to search...",
            font=('Arial', 12),
            bg='#34495e',
            fg='white'
        )
        self.stats_label.pack(pady=10)
        
    def generate_random_data(self):
        """Generate random data array"""
        if self.is_searching:
            return
            
        size = self.size_var.get()
        
        # Generate sorted array for binary search compatibility
        self.data = sorted(np.random.randint(1, 100, size))
        self.reset_visualization()
        self.plot_data()
        
    def plot_data(self, current_indices=None, found_index=None, checked_indices=None):
        """Plot the data array with highlighting"""
        self.ax.clear()
        
        if not self.data:
            return
            
        # Determine colors for each bar
        colors = []
        for i in range(len(self.data)):
            if found_index is not None and i == found_index:
                colors.append(self.colors['found'])
            elif current_indices and i in current_indices:
                colors.append(self.colors['current'])
            elif checked_indices and i in checked_indices:
                colors.append(self.colors['checked'])
            else:
                colors.append(self.colors['default'])
        
        # Create bar plot
        bars = self.ax.bar(range(len(self.data)), self.data, color=colors, edgecolor='white', linewidth=0.5)
        
        # Highlight target value if specified
        if self.target is not None:
            target_indices = [i for i, val in enumerate(self.data) if val == self.target]
            for idx in target_indices:
                bars[idx].set_edgecolor(self.colors['target'])
                bars[idx].set_linewidth(3)
        
        # Customize plot
        self.ax.set_title(f"{self.algorithm_var.get()} Visualization", color='white', fontsize=16, fontweight='bold')
        self.ax.set_xlabel("Array Index", color='white', fontsize=12)
        self.ax.set_ylabel("Value", color='white', fontsize=12)
        self.ax.tick_params(colors='white')
        
        # Add value labels on bars
        for i, bar in enumerate(bars):
            height = bar.get_height()
            self.ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                        f'{int(height)}', ha='center', va='bottom', color='white', fontsize=8)
        
        self.canvas.draw()
        
    def start_search(self):
        """Start the search algorithm"""
        if self.is_searching:
            return
            
        try:
            self.target = int(self.target_var.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid target number")
            return
            
        if not self.data:
            messagebox.showerror("Error", "Please generate data first")
            return
            
        self.animation_speed = self.speed_var.get()
        algorithm = self.algorithm_var.get()
        
        # Start search in a separate thread to prevent GUI freezing
        self.is_searching = True
        self.search_btn.config(state='disabled')
        
        search_thread = threading.Thread(target=self.run_search_algorithm, args=(algorithm,))
        search_thread.daemon = True
        search_thread.start()
        
    def run_search_algorithm(self, algorithm):
        """Execute the selected search algorithm with visualization"""
        try:
            if algorithm == "Linear Search":
                self.linear_search()
            elif algorithm == "Binary Search":
                self.binary_search()
            elif algorithm == "Jump Search":
                self.jump_search()
            elif algorithm == "Interpolation Search":
                self.interpolation_search()
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Search error: {str(e)}"))
        finally:
            self.is_searching = False
            self.root.after(0, lambda: self.search_btn.config(state='normal'))
            
    def linear_search(self):
        """Linear search with visualization"""
        checked_indices = []
        comparisons = 0
        
        for i in range(len(self.data)):
            if not self.is_searching:
                return
                
            comparisons += 1
            checked_indices.append(i)
            
            # Update visualization
            self.root.after(0, lambda idx=i, checked=checked_indices.copy(), comp=comparisons: 
                          self.update_search_visualization([idx], None, checked, comp))
            
            time.sleep(self.animation_speed)
            
            if self.data[i] == self.target:
                self.root.after(0, lambda idx=i, checked=checked_indices.copy(), comp=comparisons: 
                              self.update_search_visualization([], idx, checked, comp, True))
                return
                
        # Target not found
        self.root.after(0, lambda comp=comparisons: 
                      self.update_search_visualization([], None, checked_indices, comp, False))
        
    def binary_search(self):
        """Binary search with visualization"""
        left, right = 0, len(self.data) - 1
        checked_indices = []
        comparisons = 0
        
        while left <= right:
            if not self.is_searching:
                return
                
            mid = (left + right) // 2
            comparisons += 1
            checked_indices.append(mid)
            
            # Update visualization
            self.root.after(0, lambda m=mid, checked=checked_indices.copy(), comp=comparisons:
                          self.update_search_visualization([m], None, checked, comp))
            
            time.sleep(self.animation_speed)
            
            if self.data[mid] == self.target:
                self.root.after(0, lambda m=mid, checked=checked_indices.copy(), comp=comparisons:
                              self.update_search_visualization([], m, checked, comp, True))
                return
            elif self.data[mid] < self.target:
                left = mid + 1
            else:
                right = mid - 1
                
        # Target not found
        self.root.after(0, lambda comp=comparisons:
                      self.update_search_visualization([], None, checked_indices, comp, False))
        
    def jump_search(self):
        """Jump search with visualization"""
        n = len(self.data)
        step = int(np.sqrt(n))
        prev = 0
        checked_indices = []
        comparisons = 0
        
        # Find the block where element is present
        while self.data[min(step, n) - 1] < self.target:
            if not self.is_searching:
                return
                
            comparisons += 1
            checked_indices.append(min(step, n) - 1)
            
            self.root.after(0, lambda idx=min(step, n) - 1, checked=checked_indices.copy(), comp=comparisons:
                          self.update_search_visualization([idx], None, checked, comp))
            
            time.sleep(self.animation_speed)
            
            prev = step
            step += int(np.sqrt(n))
            if prev >= n:
                self.root.after(0, lambda comp=comparisons:
                              self.update_search_visualization([], None, checked_indices, comp, False))
                return
                
        # Linear search in the identified block
        while prev < min(step, n):
            if not self.is_searching:
                return
                
            comparisons += 1
            checked_indices.append(prev)
            
            self.root.after(0, lambda idx=prev, checked=checked_indices.copy(), comp=comparisons:
                          self.update_search_visualization([idx], None, checked, comp))
            
            time.sleep(self.animation_speed)
            
            if self.data[prev] == self.target:
                self.root.after(0, lambda idx=prev, checked=checked_indices.copy(), comp=comparisons:
                              self.update_search_visualization([], prev, checked, comp, True))
                return
            prev += 1
            
        # Target not found
        self.root.after(0, lambda comp=comparisons:
                      self.update_search_visualization([], None, checked_indices, comp, False))
        
    def interpolation_search(self):
        """Interpolation search with visualization"""
        low, high = 0, len(self.data) - 1
        checked_indices = []
        comparisons = 0
        
        while low <= high and self.target >= self.data[low] and self.target <= self.data[high]:
            if not self.is_searching:
                return
                
            if low == high:
                comparisons += 1
                checked_indices.append(low)
                
                self.root.after(0, lambda idx=low, checked=checked_indices.copy(), comp=comparisons:
                              self.update_search_visualization([idx], None, checked, comp))
                
                time.sleep(self.animation_speed)
                
                if self.data[low] == self.target:
                    self.root.after(0, lambda idx=low, checked=checked_indices.copy(), comp=comparisons:
                                  self.update_search_visualization([], low, checked, comp, True))
                    return
                break
                
            # Calculate probe position
            pos = low + int(((self.target - self.data[low]) / (self.data[high] - self.data[low])) * (high - low))
            pos = max(low, min(pos, high))  # Ensure pos is within bounds
            
            comparisons += 1
            checked_indices.append(pos)
            
            self.root.after(0, lambda p=pos, checked=checked_indices.copy(), comp=comparisons:
                          self.update_search_visualization([p], None, checked, comp))
            
            time.sleep(self.animation_speed)
            
            if self.data[pos] == self.target:
                self.root.after(0, lambda p=pos, checked=checked_indices.copy(), comp=comparisons:
                              self.update_search_visualization([], pos, checked, comp, True))
                return
            elif self.data[pos] < self.target:
                low = pos + 1
            else:
                high = pos - 1
                
        # Target not found
        self.root.after(0, lambda comp=comparisons:
                      self.update_search_visualization([], None, checked_indices, comp, False))
        
    def update_search_visualization(self, current_indices, found_index, checked_indices, comparisons, found=None):
        """Update the visualization during search"""
        self.plot_data(current_indices, found_index, checked_indices)
        
        # Update statistics
        if found is True:
            status = f"✅ Target {self.target} FOUND at index {found_index}!"
        elif found is False:
            status = f"❌ Target {self.target} NOT FOUND"
        else:
            status = f"🔍 Searching for {self.target}..."
            
        stats_text = f"{status} | Comparisons: {comparisons} | Algorithm: {self.algorithm_var.get()}"
        self.stats_label.config(text=stats_text)
        
    def reset_visualization(self):
        """Reset the visualization"""
        if self.is_searching:
            self.is_searching = False
            
        self.current_step = 0
        self.plot_data()
        self.stats_label.config(text="Ready to search...")

def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = SearchVisualizer(root)
    
    # Add some styling
    style = ttk.Style()
    style.theme_use('clam')
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("Application closed by user")

if __name__ == "__main__":
    main()
