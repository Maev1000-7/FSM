from FA_simple import *
from EFSM import *
from flask import Flask, render_template, request, send_from_directory
from werkzeug.utils import secure_filename
import io
from contextlib import redirect_stdout, redirect_stderr
import os



app = Flask(__name__)

UPLOAD_FOLDER = 'Uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)



@app.route ('/')
def index():
    return render_template("main.html", main_v = True)

@app.route('/load_fsm_bunch', methods = ['GET', 'POST'])
def load_fsm_bunch():
    return render_template("main.html", load_v = True, simulate_v = True, comp_v = True)

@app.route('/load_fsm_exams', methods = ['GET', 'POST'])
def load_fsm_exams():
    return render_template("main.html", trip_v = True, exam_v = True )



@app.route('/load_upload')
def load_upload():
    return render_template('main.html', load_v = True)

@app.route('/upload', methods = ['POST'])
def upload():
    file = request.files['fileFSM']

    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)
    
    fsm = FA_simple.read_FSM(file_path)

    out_stream = io.StringIO()
    err_stream = io.StringIO()

    with redirect_stdout(out_stream), redirect_stderr(err_stream):
        out = out_stream.getvalue()
        err = err_stream.getvalue()

    return render_template ("main.html",  error_message = err, out_message = out, load_v = True)


@app.route('/load_simulate')
def load_simulate():
    return render_template('main.html', simulate_v = True)

@app.route('/simulate', methods = ['POST'])
def simulate():

    file = request.files['fileFSM']
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    fsm = FA_simple.read_FSM(file_path)

    out_stream = io.StringIO()
    err_stream = io.StringIO()
    
    input_sequence = []
    a = request.form['IS']
    for i in a:
        input_sequence.append(i)


    with redirect_stdout(out_stream), redirect_stderr(err_stream):
        reaction, _ = fsm.move_seq_FSM(input_sequence)
    out_message = out_stream.getvalue()
    err_message = err_stream.getvalue()



    return render_template("main.html", simulated_reaction = reaction, 
                           input_seq = input_sequence, err_message = err_message, 
                           out_message = out_message, sim_fin_v = True, simulate_v = True)


@app.route('/load_comp')
def load_comp():
    return render_template('main.html', comp_v = True)

@app.route('/FSM_comp', methods = ['GET','POST'])
def complition():
    if request.method == 'POST':
        file = request.files['fileFSM']
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        fsm2 = FA_simple.read_FSM(file_path)
        fsm2.complete(comptype='loop', reaction = -1)
        fsm2.write_FSM(file_path)

        return render_template ('main.html', file_saved=True, filename=file.filename, comp_v = True)
    
    return render_template('main.html', file_saved=False, comp_v = True)

@app.route('/FSM_comp/download/<filename>')
def download_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)


@app.route('/load_semi')
def load_semi():
    return render_template('main.html', semi_v = True)

@app.route ('/FSM_semi', methods = ['POST'])
def semi():

    file = request.files['fileFSM']
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    fa = FA_simple.read_FA(file_path)

    input_sequence = []
    a = request.form['IS']
    for i in a:
        input_sequence.append(i)

    output_check = fa.accept_FA(input_sequence)

    print (fa.accept_FA(input_sequence))
    return render_template("main.html", input_seq = input_sequence, semi_check = output_check, semi_v=True, semi_fin_v=True )
    

@app.route('/load_efsm')
def load_efsm():
    return render_template('main.html', efsm_v = True)

@app.route('/efsm', methods = ['POST'])
def efsm():
    file = request.files['fileFSM']
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    efsm = EFSM.read_efa(file_path, isFSM=1)


    
    alert =  efsm.check_transitions_for_consistency()
    
    input_sequence = []
    a = request.form['IS']
    for i in a:
        input_sequence.append(i)
    
    reaction = efsm.move_seq_EFSM(input_sequence)
    
    
    return render_template("main.html", input_seq = input_sequence, reaction = reaction, alert = alert, efsm_v = True, efsm_fin_v=True)

# добавить вывод реакций на последовательность, последовательность чисел 

@app.route('/load_trip', methods=['GET', 'POST'])
def load_trip():
    if request.method == 'POST':
        
        sequences = []
        triples = []
        
        file_fa = request.files['file_fa']
        file_path = os.path.join(UPLOAD_FOLDER, file_fa.filename)
        file_fa.save(file_path)
        fsm = FA_simple.read_FSM(file_path)
        
        file_seq = request.files['file_seq']
        filename = os.path.join(UPLOAD_FOLDER, file_seq.filename)
        file_seq.save(filename)

        with open(filename, 'r') as f:
            for line in f:
                sequence = line.strip().split()
                triples.append(fsm.seq_watcher(sequence))
                sequences.append(sequence)
            
        return render_template('main.html', sequences=sequences, triples=triples, trip_v=True, trip_fin_v=True)
    
    return render_template('main.html', trip_v=True)


def read_pairs_from_file(test_path):
    input_seq = []
    reactions = []
    with open(test_path, 'r') as file:
        content = file.read()
        pairs = content.strip().split()
        for pair in pairs:
            # Разделяем каждую пару по символу '/'
            parts = pair.split('/')
            if len(parts) == 2:
                input_sym_part, reaction_part = parts
                input_seq.append(int(input_sym_part))
                reactions.append(int(reaction_part))
    return input_seq, reactions


def compare_sequences(test, fsm_reactions):
    for i, (test_seq, react_seq) in enumerate(zip(test, fsm_reactions)):
        if test_seq != react_seq:
            return False, i
    if len(test) != len(fsm_reactions):
        return False, min(len(test), len(fsm_reactions))
    return True, -1


@app.route('/exam', methods=['GET', 'POST'])
def exam():
    if request.method == 'POST':
            
            test_file = request.files['test_file']  # файл с тестом
            fsm_files = request.files.getlist('fsm_files') # список автоматов 
            
            # Сохраняем эталонный файл
            if test_file :
                test_filename = secure_filename(test_file.filename)
                test_path = os.path.join(UPLOAD_FOLDER, test_filename)
                test_file.save(test_path)
                

                input, reactions_test = read_pairs_from_file(test_path)
            
                matched = []
                mismatched = []
                
                # Обрабатываем каждый проверочный файл
                for fsm_file in fsm_files:
                    if fsm_file.filename == '':
                        continue
                    
                    if fsm_file :
                        fsm_filename = secure_filename(fsm_file.filename)
                        fsm_path = os.path.join(UPLOAD_FOLDER, fsm_filename)
                        fsm_file.save(fsm_path)
                        


                        fsm = FA_simple.read_FSM(fsm_path)
                        reactions_fsm, states_fsm = fsm.seq_catcher(input) # заполняем списки реакциями и состояниями
                        
                        
                        reactions_fsm_str = []
                        for x in reactions_fsm:
                            reactions_fsm_str.append(str(x))
                        
                        reactions_test_str = []
                        for x in reactions_test:
                            reactions_test_str.append(str(x))


                        # Сравниваем последовательности
                        is_match, mismatch_index = compare_sequences(reactions_test_str, reactions_fsm_str)
                        
                        if is_match:
                            matched.append({
                                'filename': fsm_filename,
                                'sequence': ' '.join(reactions_fsm_str)
                            })
                        else:
                            # Формируем данные для несовпадающей последовательности
                            if mismatch_index < len(reactions_fsm_str):
                                highlighted_sequence = ' '.join(reactions_fsm_str[:mismatch_index]) + \
                                    f' <span style="color:red">{reactions_fsm_str[mismatch_index]}</span>' + \
                                    (' ' + ' '.join(reactions_fsm_str[mismatch_index+1:]) if mismatch_index+1 < len(reactions_fsm_str) else '')
                                
                                highlighted_sequence = highlighted_sequence [1:]
            
                            
                            mismatched.append({
                                'filename': fsm_filename,
                                'reference_sequence': ' '.join(reactions_test_str),
                                'fsm_sequence': highlighted_sequence,
                                'mismatch_index': mismatch_index
                            })
                
                return render_template('main.html', 
                                    matched=matched, 
                                    mismatched=mismatched,
                                    reference_sequence=' '.join(reactions_test_str),
                                    exam_v = True, exam_fin_v = True, trip_v = True)
        
    return render_template('main.html', exam_v = True)



if __name__ == "__main__":
    app.run(debug = True)

# Написать про структуру веб приложения, и как встраивать отдельную функцию (доклад)


