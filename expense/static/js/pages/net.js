var columnOptions = {
    // ... (keep series and chart as they were)
    colors: ['#34c38f', '#f46a6a'], 
    stroke: {
        curve: 'smooth',
        width: [3, 3],
        dashArray: [0, 8] // Solid line for Income, dashed line for Expenses
    },
    fill: {
        type: 'pattern',
        opacity: 0.2, // Keep it subtle so it's readable
        pattern: {
            style: ['slantedLines', 'verticalLines'], // Different patterns for each series
            width: 4,
            height: 4,
            strokeWidth: 1
        }
    },
    // ... (keep the rest of your config)
};