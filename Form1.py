# Replace all of Form1's client code in Anvil. Existing Uplink API is unchanged.
from ._anvil_designer import Form1Template
from anvil import *
import anvil.server
import anvil.media
import plotly.graph_objects as go
import math

NAVY = '#18324F'
BLUE = '#2864A0'
INK = '#172C42'
MUTED = '#52677B'
LINE = '#DCE5ED'
PALE = '#F1F5F9'
WHITE = '#FFFFFF'
RISK = {'Low':'#258477','Medium':'#B77918','High':'#B74747'}
FIELDS = ['Call Failure','Complains','Subscription Length','Charge Amount',
          'Seconds of Use','Frequency of use','Frequency of SMS',
          'Distinct Called Numbers','Age Group','Tariff Plan']
# A labelled example from the public dataset's successful notebook output.
DEMO = [8,0,38,0,4370,71,5,17,3,1]
# Static fallback: documented successful run; AUC and CV F1 rounded as in report.
# Never used to generate predictions. Live results replace this if Uplink responds.
SNAPSHOT = {'customers':3150,'historical_churn_rate':495/3150,'test_rows':627,
 'training_rows':2523,'selected_model':'Random Forest','models':{
 'Logistic Regression':{'tuned_cv_f1':.595,'test':{'accuracy':542/627,'precision':88/163,'recall':88/98,'f1':176/261,'roc_auc':.945,'confusion_matrix':[[454,75],[10,88]]}},
 'Random Forest':{'tuned_cv_f1':.859,'test':{'accuracy':599/627,'precision':84/98,'recall':84/98,'f1':84/98,'roc_auc':.982,'confusion_matrix':[[515,14],[14,84]]}}}}


def label(text, size=14, bold=False, color=INK):
    return Label(text=str(text), font_size=size, bold=bold, foreground=color)


def button(text, fn, primary=True):
    b = Button(text=text, bold=True, foreground=WHITE if primary else NAVY,
               background=NAVY if primary else PALE)
    b.set_event_handler('click', fn)
    return b


def card(parent, title=None, note=None):
    p = ColumnPanel(background=WHITE, border='1px solid '+LINE)
    parent.add_component(p)
    if title: p.add_component(label(title,18,True))
    if note: p.add_component(label(note,13,False,MUTED))
    return p


def tiles(parent, items):
    row = FlowPanel(gap='medium')
    parent.add_component(row)
    for name,value,detail in items:
        p = ColumnPanel(background=WHITE,border='1px solid '+LINE)
        p.add_component(label(name,13,True,MUTED))
        p.add_component(label(value,25,True,NAVY))
        if detail: p.add_component(label(detail,12,False,MUTED))
        row.add_component(p,width=210,expand=True)
    return row


def chart(parent, data, filename, height='330px', **layout):
    p = Plot(height=height)
    p.data = data
    base = dict(paper_bgcolor=WHITE, plot_bgcolor=WHITE,
                font=dict(family='Arial, sans-serif',size=13,color=INK),
                margin=dict(l=50,r=22,t=30,b=55), autosize=True)
    base.update(layout)
    p.layout = go.Layout(**base)
    p.config = dict(responsive=True, displaylogo=False,
                    toImageButtonOptions=dict(format='png',filename=filename,scale=3))
    parent.add_component(p)
    return p


def finite_number(value, name):
    try: number=float(value)
    except (ValueError,TypeError): raise ValueError('Enter a number for '+name+'.')
    if not math.isfinite(number) or number < 0:
        raise ValueError(name+' must be finite and non-negative.')
    return number


class Form1(Form1Template):
    def __init__(self, **properties):
        self.init_components(**properties)
        self.main_panel=ColumnPanel(background=PALE)
        # Same mounting logic as the version already working in this app.
        if hasattr(self,'add_component'):
            self.add_component(self.main_panel)
        else:
            slots=self.layout.slots
            choices=[n for n in slots if 'content' in n.lower() or 'main' in n.lower()]
            if not choices: raise ValueError('No main content slot: '+str(list(slots.keys())))
            slots[choices[0]].add_component(self.main_panel)
        hero=ColumnPanel(background=NAVY)
        hero.add_component(label('Telecom Retention Intelligence',28,True,WHITE))
        hero.add_component(label('Customer churn analytics and retention planning',15,False,'#D6E4F0'))
        self.main_panel.add_component(hero)
        nav=FlowPanel(gap='small')
        self.main_panel.add_component(nav)
        self.nav={}
        for name,handler in [('Overview',self.overview),('Customer prediction',self.single),('Batch analysis',self.batch),('Retention planner',self.planner)]:
            b=button(name,handler,False); self.nav[name]=b; nav.add_component(b)
        self.body=ColumnPanel()
        self.main_panel.add_component(self.body)
        self.main_panel.add_component(label('Educational portfolio project  |  Scores are not calibrated probabilities. Use demo or authorized anonymized records only.',12,False,MUTED))
        self.batch_data=None
        self.scores=[]
        self.result_file=None
        self.single_values=dict(zip(FIELDS,DEMO))
        self.dashboard_data=SNAPSHOT
        self.dashboard_live=False
        self.overview()

    def heading(self, page, title, subtitle):
        self.body.clear()
        for name,b in self.nav.items():
            b.background=NAVY if name==page else WHITE
            b.foreground=WHITE if name==page else NAVY
        self.body.add_component(label(title,24,True))
        self.body.add_component(label(subtitle,14,False,MUTED))

    def error(self, parent, message):
        parent.add_component(label(message,14,True,RISK['High']))

    def overview(self, **event_args):
        self.heading('Overview','Executive overview','Model performance on 627 held-out customer records in the documented run.')
        status=FlowPanel(gap='small')
        self.body.add_component(status)
        status.add_component(label('Live backend results' if self.dashboard_live else 'Saved results from the successful analysis run',13,True, RISK['Low'] if self.dashboard_live else MUTED))
        status.add_component(button('Refresh from backend',self.refresh_dashboard,False))
        d=self.dashboard_data
        sel=d['selected_model']; best=d['models'][sel]['test']
        tiles(self.body,[('Customer records',format(d['customers'],','),'Historical dataset'),
                         ('Observed churn',format(d['historical_churn_rate'],'.2%'),'Historical rate'),
                         ('Test accuracy',format(best['accuracy'],'.2%'),sel),
                         ('ROC-AUC',format(best['roc_auc'],'.3f'),'Held-out discrimination')])
        panel=card(self.body,'Model performance','Both models evaluated on the same holdout. Selected using training CV F1.')
        keys=['accuracy','precision','recall','f1','roc_auc']
        names=['Accuracy','Precision','Recall','F1','ROC-AUC']
        traces=[]
        for name,color in [('Logistic Regression','#9AB4CD'),('Random Forest',BLUE)]:
            vals=[d['models'][name]['test'][k] for k in keys]
            traces.append(go.Bar(name=name,x=names,y=vals,marker=dict(color=color),
                              text=[format(v,'.1%') for v in vals],textposition='auto',hovertemplate='%{x}: %{y:.3f}<extra>%{fullData.name}</extra>'))
        chart(panel,traces,'model_comparison',height='360px',barmode='group',
              yaxis=dict(range=[0,1.08],tickformat='.0%',gridcolor=LINE),
              legend=dict(orientation='h',x=0,y=1.14),margin=dict(l=55,r=15,t=65,b=45))
        cm=best['confusion_matrix']
        panel=card(self.body,'Confusion matrix — '+sel,'Actual classes are rows; predictions are columns.')
        chart(panel,[go.Heatmap(z=cm,x=['Retained','Churned'],y=['Retained','Churned'],
              colorscale=[[0,'#EDF3F9'],[1,BLUE]],showscale=False,
              hovertemplate='Actual %{y}<br>Predicted %{x}<br>Records: %{z}<extra></extra>')],
              'confusion_matrix',height='310px',xaxis=dict(title='Predicted class'),
              yaxis=dict(title='Actual class',autorange='reversed'),
              annotations=[dict(x=['Retained','Churned'][j],y=['Retained','Churned'][i],text=str(cm[i][j]),showarrow=False,font=dict(size=22,color=WHITE if cm[i][j]>max(max(r) for r in cm)*.5 else INK)) for i in range(2) for j in range(2)])
        tiles(panel,[('Churners found',str(cm[1][1]),'True positives'),('Churners missed',str(cm[1][0]),'False negatives'),('Unnecessary flags',str(cm[0][1]),'False positives')])
        self.body.add_component(label('The saved overview is available without Uplink. Scoring and demo CSV downloads require a connected backend.',13,False,MUTED))

    def refresh_dashboard(self, **event_args):
        try:
            d=anvil.server.call('get_dashboard')
            # Validate the fields before replacing the known saved summary.
            _=d['models'][d['selected_model']]['test']['confusion_matrix']
            self.dashboard_data=d; self.dashboard_live=True
            self.overview()
        except Exception:
            self.dashboard_data=SNAPSHOT; self.dashboard_live=False; self.overview()
            self.error(self.body,'Backend unavailable. The saved analysis remains visible. Start the deployment notebook and retry.')

    def single(self, **event_args):
        self.heading('Customer prediction','Individual customer prediction','Score one record using the selected trained model.')
        p=card(self.body,'Customer information','All usage values refer to the dataset observation window. Charge Amount is a code, not a currency value.')
        self.inputs={}
        cats={'Complains':[('No',0),('Yes',1)],'Age Group':[(str(i),i) for i in range(1,6)],
              'Tariff Plan':[('Pay as you go (1)',1),('Contractual (2)',2)],'Charge Amount':[(str(i),i) for i in range(11)]}
        row=FlowPanel(gap='medium'); p.add_component(row)
        for f in FIELDS:
            group=ColumnPanel()
            group.add_component(label('Complaint recorded' if f=='Complains' else f,13,True))
            v=self.single_values.get(f)
            if f in cats: c=DropDown(items=cats[f],selected_value=v)
            else: c=TextBox(type='number',text=str(v) if v is not None else '',placeholder='Non-negative number')
            group.add_component(c); self.inputs[f]=c
            row.add_component(group,width=190,expand=True)
        actions=FlowPanel(); p.add_component(actions)
        actions.add_component(button('Calculate churn score',self.run_single))
        actions.add_component(button('Reset demo values',self.reset_single,False))
        self.single_result=ColumnPanel(); self.body.add_component(self.single_result)
        self.single_result.add_component(label('Run a prediction to see the model score and risk band.',14,False,MUTED))

    def reset_single(self, **event_args):
        self.single_values=dict(zip(FIELDS,DEMO)); self.single()

    def run_single(self, **event_args):
        self.single_result.clear()
        try:
            values={}
            for f,c in self.inputs.items():
                v=c.selected_value if isinstance(c,DropDown) else c.text
                values[f]=finite_number(v,f)
                if values[f]!=int(values[f]): raise ValueError(f+' must be a whole number.')
                values[f]=int(values[f])
            self.single_values=values
        except ValueError as e:
            self.error(self.single_result,str(e)); return
        try: r=anvil.server.call('predict_customer',values)
        except Exception:
            self.error(self.single_result,'Prediction failed. Check the Uplink connection and input values, then retry.'); return
        score=float(r['score']); band=r['band']
        panel=card(self.single_result,'Prediction result','Model score, not a calibrated probability of churn.')
        tiles(panel,[('Churn score',format(score,'.1%'),'Ranking score'),('Risk band',band,'Illustrative thresholds'),('Predicted class','Churn' if r['prediction'] else 'Retained','Threshold 0.50')])
        chart(panel,[go.Indicator(mode='gauge+number',value=100*score,
                  number=dict(suffix='%',valueformat='.1f'),
                  gauge=dict(axis=dict(range=[0,100]),bar=dict(color=NAVY),
                  steps=[dict(range=[0,30],color='#D7EEE8'),dict(range=[30,70],color='#F5E9CE'),dict(range=[70,100],color='#F5DADA')]))],
                  'customer_churn_score',height='245px',margin=dict(l=35,r=35,t=25,b=15))
        panel.add_component(label('Risk bands: Low < 0.30; Medium 0.30 to < 0.70; High ≥ 0.70.',13,False,MUTED))

    def batch(self, **event_args):
        self.heading('Batch analysis','Batch customer analysis','Upload a CSV, rank customers and export the scored records.')
        p=card(self.body,'Upload customer data','Maximum 5,000 records and 2 MB. Use the same ten predictor headers as the demo file.')
        actions=FlowPanel(); p.add_component(actions)
        actions.add_component(button('Download demo CSV',self.download_demo,False))
        loader=FileLoader(multiple=False); loader.set_event_handler('change',self.run_batch); actions.add_component(loader)
        self.batch_output=ColumnPanel(); self.body.add_component(self.batch_output)
        if self.batch_data: self.render_batch()
        else: self.batch_output.add_component(label('No batch scored yet.',14,False,MUTED))

    def download_demo(self, **event_args):
        try: anvil.media.download(anvil.server.call('download_template'))
        except Exception: alert('Demo download requires the connected Python backend.')

    def run_batch(self, file, **event_args):
        if file is None: return
        self.batch_output.clear(); self.batch_data=None; self.scores=[]; self.result_file=None
        try:
            if len(file.get_bytes())>2000000: raise ValueError('CSV must be below 2 MB.')
            r=anvil.server.call('predict_batch',file)
            self.batch_data=r; self.scores=sorted([float(v) for v in r['scores']],reverse=True); self.result_file=r['file']
        except Exception:
            self.error(self.batch_output,'Unable to score this file. Check the CSV format, required fields and backend connection.'); return
        self.render_batch()

    def render_batch(self):
        self.batch_output.clear(); r=self.batch_data
        tiles(self.batch_output,[('Scored records',str(r['count']),'Latest uploaded batch'),('Low risk',str(r['bands']['Low']),'Score below 0.30'),('Medium risk',str(r['bands']['Medium']),'0.30 to below 0.70'),('High risk',str(r['bands']['High']),'0.70 and above')])
        p=card(self.batch_output,'Risk distribution','Counts from the uploaded batch, not the historical dataset.')
        names=['Low','Medium','High']
        chart(p,[go.Bar(x=names,y=[r['bands'][n] for n in names],marker=dict(color=[RISK[n] for n in names]),text=[r['bands'][n] for n in names],textposition='auto')],'batch_risk_distribution',height='290px',yaxis=dict(title='Records',rangemode='tozero',gridcolor=LINE))
        p=card(self.batch_output,'Highest-ranked predictions','Preview from the backend. The downloadable CSV retains original record fields.')
        # Backend preview does not return IDs. Display ranking rather than inventing identifiers.
        grid=DataGrid(columns=[{'id':'rank','title':'Rank','data_key':'rank'},{'id':'score','title':'Score','data_key':'score'},{'id':'class','title':'Predicted class','data_key':'class'},{'id':'band','title':'Risk band','data_key':'band'}],show_page_controls=False,rows_per_page=10)
        for i,v in enumerate(r['preview'],1):
            grid.add_component(DataRowPanel(auto_display_data=True,item={'rank':i,'score':format(v['Churn Score'],'.1%'),'class':'Churn' if v['Predicted Churn'] else 'Retained','band':v['Risk Band']}))
        p.add_component(grid)
        actions=FlowPanel(); p.add_component(actions)
        actions.add_component(button('Download ranked predictions',self.download_predictions))
        actions.add_component(button('Open retention planner',self.planner,False))

    def download_predictions(self, **event_args):
        if self.result_file is not None: anvil.media.download(self.result_file)

    def planner(self, **event_args):
        self.heading('Retention planner','Retention campaign planner','Explore budget allocation and break-even requirements using the latest scored batch.')
        if not self.scores:
            self.body.add_component(label('Score a batch first. The planner will use its ranked customer scores.',14,False,MUTED))
            self.body.add_component(button('Go to batch analysis',self.batch)); return
        p=card(self.body,'Campaign assumptions','Use a consistent currency unit. Net retention value excludes the contact cost entered separately.')
        self.planner_fields={}; row=FlowPanel(gap='medium'); p.add_component(row)
        for key,title,default in [('budget','Campaign budget',1000),('cost','Contact cost per customer',10),('margin','Net value per successful retention',100)]:
            field=ColumnPanel(); field.add_component(label(title,13,True)); c=TextBox(type='number',text=str(default)); field.add_component(c); self.planner_fields[key]=c; row.add_component(field,width=210,expand=True)
        p.add_component(button('Calculate campaign',self.run_planner))
        self.plan_result=ColumnPanel(); self.body.add_component(self.plan_result)
        self.run_planner()

    def run_planner(self, **event_args):
        self.plan_result.clear()
        try:
            p={k:finite_number(v.text,k) for k,v in self.planner_fields.items()}
            if p['cost']<=0 or p['margin']<=0: raise ValueError('Contact cost and retention value must be positive.')
            n=min(len(self.scores),int(p['budget']/p['cost']))
            spend=n*p['cost']; needed=math.ceil(spend/p['margin']) if n else 0
        except (ValueError,OverflowError) as e:
            self.error(self.plan_result,str(e)); return
        rate=needed/n if n else None
        tiles(self.plan_result,[('Targeted records',str(n),'Of '+str(len(self.scores))+' scored'),('Campaign spend',format(spend,',.2f'),'Currency units'),('Break-even retentions',str(needed),'Successful retentions needed'),('Required success rate',format(rate,'.1%') if rate is not None else 'N/A','Of targeted records')])
        p=card(self.plan_result,'Targeting and feasibility')
        if not n:
            p.add_component(label('No customers can be contacted under these assumptions.',14,True)); return
        p.add_component(label('Lowest targeted score: '+format(self.scores[n-1],'.1%'),15,True))
        chart(p,[go.Bar(x=['Targeted records','Break-even retentions'],y=[n,needed],marker=dict(color=[BLUE,'#7896AE']),text=[n,needed],textposition='auto')],'campaign_break_even',height='280px',yaxis=dict(title='Records',rangemode='tozero',gridcolor=LINE))
        if needed>n: self.error(p,'Break-even is impossible under the current assumptions.')
        p.add_component(label('This is a hypothetical scenario, not an estimate of campaign success or causal retention impact.',13,False,MUTED))
