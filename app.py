import dash
from dash import dcc, html, callback, Input, Output, State, ALL
import plotly.graph_objects as go
from data import CPU_DATA, MEMORY_DATA, HTTP_DATA, RESPONSE_TIME_DATA
import datetime
import json

# Initialiser l'app Dash
app = dash.Dash(__name__)

# Style colors
COLORS = {
    'sidebar_bg': '#0B1929',
    'main_bg': '#f5f5f5',
    'card_bg': '#ffffff',
    'text_light': '#ffffff',
    'text_dark': '#1a1a1a',
    'primary': '#E91E63',
    'secondary': '#2196F3',
    'border': '#e0e0e0',
    'success': '#4CAF50',
    'warning': '#FFC107',
    'danger': '#F44336'
}

# Données de machines
MACHINES = {
    'server-01': {'ip': '172.30.0.57', 'status': 'active', 'cpu': 45, 'memory': 62, 'requests': 1250},
    'server-02': {'ip': '172.30.0.58', 'status': 'active', 'cpu': 38, 'memory': 55, 'requests': 980},
    'server-03': {'ip': '172.30.0.59', 'status': 'warning', 'cpu': 78, 'memory': 85, 'requests': 2100},
    'server-04': {'ip': '172.30.0.60', 'status': 'inactive', 'cpu': 5, 'memory': 12, 'requests': 0},
    'server-05': {'ip': '172.30.0.61', 'status': 'active', 'cpu': 52, 'memory': 68, 'requests': 1580},
}

ERRORS = [
    {'id': 1, 'machine': 'server-03', 'error': 'High CPU Usage', 'severity': 'warning', 'time': '10:45 AM'},
    {'id': 2, 'machine': 'server-03', 'error': 'Memory Threshold Exceeded', 'severity': 'danger', 'time': '10:42 AM'},
    {'id': 3, 'machine': 'server-04', 'error': 'Service Offline', 'severity': 'danger', 'time': '09:30 AM'},
]

# ==================== MINI CHARTS ====================

def create_mini_cpu_chart():
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=CPU_DATA['timestamp'],
        y=CPU_DATA['cpu_usage'],
        mode='lines',
        line=dict(color=COLORS['primary'], width=2),
        fill='tozeroy',
        fillcolor='rgba(233, 30, 99, 0.1)'
    ))
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        height=80,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False, zeroline=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, visible=False),
        hovermode=False,
        showlegend=False
    )
    return fig

def create_mini_memory_chart():
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=MEMORY_DATA['timestamp'],
        y=MEMORY_DATA['memory_usage'],
        mode='lines',
        line=dict(color=COLORS['secondary'], width=2),
        fill='tozeroy',
        fillcolor='rgba(33, 150, 243, 0.1)'
    ))
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        height=80,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False, zeroline=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, visible=False),
        hovermode=False,
        showlegend=False
    )
    return fig

# ==================== SIDEBAR ====================

sidebar = html.Div(
    style={
        'position': 'fixed',
        'left': 0,
        'top': 0,
        'width': '280px',
        'height': '100vh',
        'backgroundColor': COLORS['sidebar_bg'],
        'padding': '30px 0',
        'boxShadow': '2px 0 10px rgba(0, 0, 0, 0.3)',
        'overflowY': 'auto',
        'zIndex': 1000
    },
    children=[
        html.Div(
            style={
                'padding': '30px 25px',
                'borderBottom': f'2px solid {COLORS["primary"]}',
                'marginBottom': '30px',
                'textAlign': 'center'
            },
            children=[
                html.H3(
                    'MONITORING SERVER',
                    style={
                        'color': COLORS['text_light'],
                        'margin': '0',
                        'fontSize': '1.5em',
                        'fontWeight': 'bold',
                        'letterSpacing': '2px'
                    }
                )
            ]
        ),

        # Sections
        html.Div(
            style={'padding': '0 15px', 'paddingTop': '20px'},
            children=[
                html.P('Sections', style={'color': '#999', 'fontSize': '0.85em', 'padding': '0 18px', 'marginBottom': '12px', 'fontWeight': 'bold', 'textTransform': 'uppercase', 'letterSpacing': '1px'}),
                html.Div(
                    'Overview',
                    id='section-overview',
                    style={
                        'padding': '16px 18px',
                        'color': COLORS['text_light'],
                        'backgroundColor': 'rgba(33, 150, 243, 0.2)',
                        'cursor': 'pointer',
                        'borderRadius': '8px',
                        'marginBottom': '12px',
                        'fontSize': '1em',
                        'fontWeight': '500',
                        'border': f'2px solid {COLORS["secondary"]}',
                        'transition': 'all 0.3s ease'
                    },
                    n_clicks=0
                ),
                html.Div(
                    'Machine Details',
                    id='section-details',
                    style={
                        'padding': '16px 18px',
                        'color': COLORS['text_light'],
                        'cursor': 'pointer',
                        'borderRadius': '8px',
                        'marginBottom': '12px',
                        'fontSize': '1em',
                        'fontWeight': '500',
                        'border': f'2px solid transparent',
                        'transition': 'all 0.3s ease'
                    },
                    n_clicks=0
                ),
                html.Div(
                    'Error Management',
                    id='section-errors',
                    style={
                        'padding': '16px 18px',
                        'color': COLORS['text_light'],
                        'cursor': 'pointer',
                        'borderRadius': '8px',
                        'marginBottom': '12px',
                        'fontSize': '1em',
                        'fontWeight': '500',
                        'border': f'2px solid transparent',
                        'transition': 'all 0.3s ease'
                    },
                    n_clicks=0
                ),
                html.Div(
                    'Settings',
                    id='section-settings',
                    style={
                        'padding': '16px 18px',
                        'color': COLORS['text_light'],
                        'cursor': 'pointer',
                        'borderRadius': '8px',
                        'marginBottom': '12px',
                        'fontSize': '1em',
                        'fontWeight': '500',
                        'border': f'2px solid transparent',
                        'transition': 'all 0.3s ease'
                    },
                    n_clicks=0
                ),
            ]
        ),
        
        html.Div(
            style={
                'position': 'absolute',
                'bottom': '0',
                'left': '0',
                'right': '0',
                'padding': '25px',
                'borderTop': f'1px solid rgba(255, 255, 255, 0.1)',
            },
            children=[
                html.Div(
                    'Account',
                    style={
                        'color': COLORS['text_light'],
                        'fontSize': '0.95em',
                        'marginBottom': '15px',
                        'cursor': 'pointer',
                        'fontWeight': '500'
                    }
                ),
                html.Div(
                    'Logout',
                    style={
                        'color': COLORS['primary'],
                        'cursor': 'pointer',
                        'fontSize': '0.95em',
                        'fontWeight': '500'
                    }
                ),
            ]
        ),
    ]
)

# ==================== TAB CONTENT ====================

# TAB 1: DASHBOARD OVERVIEW
dashboard_tab = html.Div([
    # Search bar
    html.Div(
        style={
            'display': 'flex',
            'gap': '15px',
            'marginBottom': '30px',
            'alignItems': 'center'
        },
        children=[
            dcc.Input(
                id='search-input',
                type='text',
                placeholder='Search machines...',
                style={
                    'padding': '12px 18px',
                    'borderRadius': '6px',
                    'border': f'2px solid {COLORS["border"]}',
                    'fontSize': '1em',
                    'width': '350px',
                    'boxShadow': '0 2px 4px rgba(0, 0, 0, 0.05)',
                    'transition': 'all 0.3s ease'
                }
            ),
            html.Div(id='machine-count', style={'fontSize': '0.95em', 'color': '#666'}),
        ]
    ),

    # Machines list (rows with graphs)
    html.Div(
        id='machines-grid',
        style={
            'display': 'flex',
            'flexDirection': 'column',
            'gap': '15px',
            'marginBottom': '30px'
        }
    ),

    # Store for selected machine
    dcc.Store(id='selected-machine-store', data=None),
])

# TAB 2: MACHINE DETAILS
machine_details_tab = html.Div([
    html.Div(
        id='machine-details-content',
        children=[
            html.Div('Select a machine to view details', style={'textAlign': 'center', 'padding': '40px', 'color': '#999'})
        ]
    ),
    dcc.Store(id='machine-details-store', data=None),
])

# TAB 3: ERROR MANAGEMENT
error_tab = html.Div([
    html.H3('Error Management', style={'marginBottom': '20px', 'color': COLORS['text_dark']}),
    
    html.Div(
        id='errors-list',
        style={
            'display': 'grid',
            'gridTemplateColumns': '1fr',
            'gap': '15px'
        }
    ),
])

# TAB 4: SETTINGS
settings_tab = html.Div([
    html.Div(style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '30px'}, children=[
        # Add Machine
        html.Div([
            html.H3('Add New Machine', style={'marginBottom': '20px', 'color': COLORS['text_dark']}),
            html.Div([
                html.Label('Machine Name:', style={'fontWeight': 'bold', 'marginBottom': '8px'}),
                dcc.Input(
                    id='add-machine-name',
                    type='text',
                    placeholder='e.g., server-06',
                    style={
                        'width': '100%',
                        'padding': '10px',
                        'borderRadius': '6px',
                        'border': f'1px solid {COLORS["border"]}',
                        'marginBottom': '15px'
                    }
                ),
                html.Label('IP Address:', style={'fontWeight': 'bold', 'marginBottom': '8px'}),
                dcc.Input(
                    id='add-machine-ip',
                    type='text',
                    placeholder='e.g., 172.30.0.62',
                    style={
                        'width': '100%',
                        'padding': '10px',
                        'borderRadius': '6px',
                        'border': f'1px solid {COLORS["border"]}',
                        'marginBottom': '15px'
                    }
                ),
                html.Button(
                    'Add Machine',
                    id='add-machine-btn',
                    style={
                        'width': '100%',
                        'padding': '12px',
                        'backgroundColor': COLORS['success'],
                        'color': 'white',
                        'border': 'none',
                        'borderRadius': '6px',
                        'cursor': 'pointer',
                        'fontWeight': 'bold',
                        'fontSize': '1em'
                    }
                ),
            ], style={'backgroundColor': COLORS['card_bg'], 'padding': '20px', 'borderRadius': '8px', 'boxShadow': '0 2px 8px rgba(0, 0, 0, 0.1)', 'border': f'1px solid {COLORS["border"]}'}),
        ]),

        # Existing Machines
        html.Div([
            html.H3('Existing Machines', style={'marginBottom': '20px', 'color': COLORS['text_dark']}),
            html.Div(
                id='machines-settings-list',
                style={
                    'backgroundColor': COLORS['card_bg'],
                    'padding': '20px',
                    'borderRadius': '8px',
                    'boxShadow': '0 2px 8px rgba(0, 0, 0, 0.1)',
                    'border': f'1px solid {COLORS["border"]}',
                    'maxHeight': '400px',
                    'overflowY': 'auto'
                }
            ),
        ]),
    ]),
    
    dcc.Store(id='machines-store', data=MACHINES),
])

# ==================== LAYOUT ====================

app.layout = html.Div(
    style={
        'display': 'flex',
        'height': '100vh',
        'margin': '0',
        'padding': '0'
    },
    children=[
        sidebar,
        
        html.Div(
            style={
                'marginLeft': '280px',
                'flex': '1',
                'overflow': 'auto',
                'backgroundColor': COLORS['main_bg'],
                'padding': '30px'
            },
            children=[
                # Header
                html.Div(
                    style={
                        'marginBottom': '30px',
                        'backgroundColor': COLORS['card_bg'],
                        'padding': '25px 30px',
                        'borderRadius': '8px',
                        'boxShadow': '0 2px 8px rgba(0, 0, 0, 0.1)',
                        'border': f'1px solid {COLORS["border"]}'
                    },
                    children=[
                        html.H2(
                            'Server Monitoring Dashboard',
                            style={
                                'margin': '0',
                                'fontSize': '1.5em',
                                'color': COLORS['text_dark']
                            }
                        ),
                        html.P(
                            'Real-time monitoring and management of your infrastructure',
                            style={
                                'margin': '8px 0 0 0',
                                'fontSize': '0.95em',
                                'color': '#666'
                            }
                        ),
                    ]
                ),

                # Content area - changes based on section selected
                html.Div(
                    id='main-content',
                    style={
                        'backgroundColor': COLORS['card_bg'],
                        'borderRadius': '8px',
                        'boxShadow': '0 2px 8px rgba(0, 0, 0, 0.1)',
                        'border': f'1px solid {COLORS["border"]}',
                        'padding': '30px'
                    },
                    children=[dashboard_tab]
                ),
                
                # Store to track current section
                dcc.Store(id='current-section', data='overview'),
            ]
        )
    ]
)

# ==================== CALLBACKS ====================

@callback(
    Output('main-content', 'children'),
    Output('current-section', 'data'),
    Input('section-overview', 'n_clicks'),
    Input('section-details', 'n_clicks'),
    Input('section-errors', 'n_clicks'),
    Input('section-settings', 'n_clicks'),
    State('current-section', 'data'),
    prevent_initial_call=False
)
def change_section(clicks_overview, clicks_details, clicks_errors, clicks_settings, current):
    if not callback.ctx.triggered:
        return dashboard_tab, 'overview'
    
    trigger_id = callback.ctx.triggered[0]['prop_id'].split('.')[0]
    
    if trigger_id == 'section-overview':
        return dashboard_tab, 'overview'
    elif trigger_id == 'section-details':
        return machine_details_tab, 'details'
    elif trigger_id == 'section-errors':
        return error_tab, 'errors'
    elif trigger_id == 'section-settings':
        return settings_tab, 'settings'
    
    return dashboard_tab, 'overview'


@callback(
    Output('machines-grid', 'children'),
    Output('machine-count', 'children'),
    Input('search-input', 'value'),
    prevent_initial_call=False
)
def update_machines_grid(search_value):
    machines_list = []
    search_value = search_value.lower() if search_value else ''
    
    for machine_id, machine_data in MACHINES.items():
        if search_value in machine_id.lower() or search_value in machine_data['ip'].lower():
            status_color = {
                'active': COLORS['success'],
                'warning': COLORS['warning'],
                'inactive': COLORS['danger']
            }.get(machine_data['status'], COLORS['secondary'])
            
            machines_list.append(
                html.Div(
                    id={'type': 'machine-card', 'index': machine_id},
                    style={
                        'backgroundColor': COLORS['card_bg'],
                        'padding': '20px',
                        'borderRadius': '8px',
                        'boxShadow': '0 2px 8px rgba(0, 0, 0, 0.1)',
                        'border': f'2px solid {status_color}',
                        'cursor': 'pointer',
                        'transition': 'all 0.3s ease',
                        'hover': {'transform': 'scale(1.05)'}
                    },
                    n_clicks=0,
                    children=[
                        html.Div([
                            html.H4(
                                machine_id,
                                style={'margin': '0 0 10px 0', 'color': COLORS['text_dark']}
                            ),
                            html.P(
                                f"IP: {machine_data['ip']}",
                                style={'margin': '5px 0', 'fontSize': '0.9em', 'color': '#666'}
                            ),
                            html.P(
                                f"Status: {machine_data['status'].upper()}",
                                style={'margin': '5px 0', 'fontSize': '0.9em', 'color': status_color, 'fontWeight': 'bold'}
                            ),
                            html.Hr(style={'margin': '15px 0', 'borderColor': COLORS['border']}),
                            html.Div(style={'display': 'grid', 'gridTemplateColumns': '1fr 1fr', 'gap': '10px'}, children=[
                                html.Div([
                                    html.P('CPU', style={'margin': '0 0 10px 0', 'fontSize': '0.8em', 'color': '#999'}),
                                    dcc.Graph(
                                        id={'type': 'cpu-graph', 'index': machine_id},
                                        figure=create_mini_cpu_chart(),
                                        style={'margin': '0', 'height': '80px'},
                                        config={'responsive': True, 'displayModeBar': False}
                                    )
                                ]),
                                html.Div([
                                    html.P('Memory', style={'margin': '0 0 10px 0', 'fontSize': '0.8em', 'color': '#999'}),
                                    dcc.Graph(
                                        id={'type': 'memory-graph', 'index': machine_id},
                                        figure=create_mini_memory_chart(),
                                        style={'margin': '0', 'height': '80px'},
                                        config={'responsive': True, 'displayModeBar': False}
                                    )
                                ]),
                            ]),
                        ])
                    ]
                )
            )
    
    count_text = f"Showing {len(machines_list)} machine(s)"
    return machines_list, count_text


@callback(
    Output('machines-settings-list', 'children'),
    Input('machines-store', 'data')
)
def update_machines_settings(machines_data):
    machines_list = []
    for machine_id, machine_data in machines_data.items():
        machines_list.append(
            html.Div(
                style={
                    'display': 'flex',
                    'justifyContent': 'space-between',
                    'alignItems': 'center',
                    'padding': '12px',
                    'borderBottom': f'1px solid {COLORS["border"]}',
                    'marginBottom': '10px'
                },
                children=[
                    html.Div([
                        html.P(machine_id, style={'margin': '0', 'fontWeight': 'bold', 'color': COLORS['text_dark']}),
                        html.P(machine_data['ip'], style={'margin': '5px 0 0 0', 'fontSize': '0.9em', 'color': '#666'}),
                    ]),
                    html.Div([
                        html.Button(
                            'Edit',
                            style={
                                'padding': '6px 12px',
                                'marginRight': '8px',
                                'backgroundColor': COLORS['secondary'],
                                'color': 'white',
                                'border': 'none',
                                'borderRadius': '4px',
                                'cursor': 'pointer',
                                'fontSize': '0.85em'
                            }
                        ),
                        html.Button(
                            'Delete',
                            style={
                                'padding': '6px 12px',
                                'backgroundColor': COLORS['danger'],
                                'color': 'white',
                                'border': 'none',
                                'borderRadius': '4px',
                                'cursor': 'pointer',
                                'fontSize': '0.85em'
                            }
                        ),
                    ]),
                ]
            )
        )
    return machines_list


@callback(
    Output('errors-list', 'children'),
    Input('current-section', 'data')
)
def update_errors_list(current_section):
    if current_section != 'errors':
        return []
    
    errors_list = []
    for error in ERRORS:
        severity_color = {
            'warning': COLORS['warning'],
            'danger': COLORS['danger'],
            'info': COLORS['secondary']
        }.get(error['severity'], COLORS['secondary'])
        
        errors_list.append(
            html.Div(
                style={
                    'backgroundColor': COLORS['card_bg'],
                    'padding': '20px',
                    'borderRadius': '8px',
                    'boxShadow': '0 2px 8px rgba(0, 0, 0, 0.1)',
                    'border': f'2px solid {severity_color}',
                    'display': 'flex',
                    'justifyContent': 'space-between',
                    'alignItems': 'center'
                },
                children=[
                    html.Div([
                        html.P(f"{error['machine']}: {error['error']}", style={'margin': '0', 'fontWeight': 'bold', 'color': COLORS['text_dark']}),
                        html.P(error['time'], style={'margin': '8px 0 0 0', 'fontSize': '0.9em', 'color': '#666'}),
                    ]),
                    html.Div(
                        error['severity'].upper(),
                        style={
                            'padding': '8px 16px',
                            'backgroundColor': severity_color,
                            'color': 'white',
                            'borderRadius': '4px',
                            'fontWeight': 'bold',
                            'fontSize': '0.85em'
                        }
                    ),
                ]
            )
        )
    
    return errors_list


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)
