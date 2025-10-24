import os
import yaml
from pytorch_lightning.loggers import CSVLogger
from datetime import datetime
import matplotlib.pyplot as plt

# custom
from exp.utils.exp_utils import load_metrics_lightning, plot_at_runtime, savefig

class ExperimentManager:
    def __init__(self, log_dir, dev_mode=True):
        """ Module of the XP Experiment manager to be called during experiment runtime.
        - it creates meta file and update it at the end of the run.
        - it plots metrics as the run progresses

        [Args]
        log_dir (str): path to the logs folder
        dev_mode (bool): if True, enter dev mode; operations are completely skipped.
            ExperimentManager can be called but nothing will be done.
            This exists so that the it does not save metafiles/ plots to a non-existing experiment/run,
            when logging is not being done.
            And to clean up the code in the main code, avoiding extra conditional statements.
        
        """        
        self.log_dir = log_dir
        self.dev_mode = dev_mode

        # compute the experiment name for the plot filename
        split_path = self.log_dir.split(os.sep)
        self.plot_file_name = split_path[-2] + "." + split_path[-1] + "-progress"

        if not self.dev_mode:
            self.meta_file_path = os.path.join(self.log_dir, "meta.yaml")
            info = {
                "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": 'running',
                "finished_time": "",
                "duration": "",
            }

            # Make sure path exists
            os.makedirs(os.path.dirname(self.meta_file_path), exist_ok=True)

            # To ensure the file is created if it doesn't exist, use 'w+' 
            with open(self.meta_file_path, 'w+') as f:
                yaml.dump(info, f)

    def update_meta_file_finished(self):
        """ Update metafile to finish experiment

        - Sets status as finished 
        - Sets finished_time: what time experiment finished
        - Sets duration: how long experiment took
        """
        if not self.dev_mode and os.path.exists(self.meta_file_path):
                with open(self.meta_file_path, 'r') as f:
                    info = yaml.safe_load(f)

                # set status
                info["status"] = "finished"

                # set finished time
                info["finished_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                # calculate duration
                info["duration"] = self._calculate_duration(info["created"], info["finished_time"])
                
                with open(self.meta_file_path, 'w') as f:
                    yaml.dump(info, f)

    def _calculate_duration(self, start_time, end_time):
        """ Calculate how much time between two time stamps

        [Args]
        start_time, end_time (str): time stamps in the format "%Y-%m-%d %H:%M:%S"

        [Returns]
        duration (str): duration in the format "d h m s" (days, hours, minutes, seconds)
        """

        # Convert strings to datetime objects
        format_str = "%Y-%m-%d %H:%M:%S"
        dt1 = datetime.strptime(start_time, format_str)
        dt2 = datetime.strptime(end_time, format_str)

        # Calculate the difference
        delta = dt2 - dt1

        # Breakdown the difference into days, hours, minutes, seconds
        days = delta.days
        hours, remainder = divmod(delta.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        # Create a list of non-zero time components
        time_components = []
        if days > 0:
            time_components.append(f"{days}d")
        if hours > 0:
            time_components.append(f"{hours}h")
        if minutes > 0:
            time_components.append(f"{minutes}m")
        if seconds > 0:
            time_components.append(f"{seconds}s")

        # Join the components into a single string, separated by spaces
        duration = " ".join(time_components)
        return duration

    def plot(self):
        dataframes = load_metrics_lightning([self.log_dir])       

        # Create a figure with 2 subplots in a row
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), dpi = 100)

        # Plot on the first subplot
        # Each entry in dataframes, x, is a dictionary {'name', 'df'}
        plt.sca(ax1) # focus on axis 1
        for x in dataframes:
            plot_at_runtime(x['df'], metric='loss')
        ax1.set_title('Loss')
        ax1.set_xlabel('Epochs', fontsize=14)
        ax1.set_ylabel('Loss', fontsize=14)
        ax1.legend()

        # Plot on the second subplot
        plt.sca(ax2) # focus on axis 2
        for x in dataframes:
            plot_at_runtime(x['df'], metric='acc')
        ax2.set_title('Accuracy')
        ax2.set_xlabel('Epochs', fontsize=14)
        ax2.set_ylabel('Accuracy (%)', fontsize=14)
        ax2.legend()

        # Adjust layout and show plot
        plt.tight_layout()
        
        # save figure
        savefig(self.plot_file_name, temp_p=True, quiet=True)
        plt.close()
