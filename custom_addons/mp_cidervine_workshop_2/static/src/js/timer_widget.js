/** @odoo-module **/

import { Component } from "@odoo/owl";

export class TimerWidget extends Component {
    static template = "TimerWidgetTemplate"; // Match the template you define in XML

    setup() {
        const startTime = this.props.startTime;
        const now = new Date();
        this.timeElapsed = Math.max(0, Math.floor((now - new Date(startTime)) / 1000)); // Seconds elapsed
        this.intervalId = setInterval(() => {
            this.timeElapsed += 1;
            this.render(); // Re-render the component
        }, 1000);
    }

    willUnmount() {
        // Clean up the interval when the component is removed
        clearInterval(this.intervalId);
    }

    get formattedTime() {
        const hours = Math.floor(this.timeElapsed / 3600);
        const minutes = Math.floor((this.timeElapsed % 3600) / 60);
        const seconds = this.timeElapsed % 60;
        return `${hours.toString().padStart(2, "0")}:${minutes
            .toString()
            .padStart(2, "0")}:${seconds.toString().padStart(2, "0")}`;
    }
}


import fieldRegistry from "@web/field_registry";
import { TimerWidget } from "./timer_widget";

fieldRegistry.add("timer_widget", TimerWidget);
