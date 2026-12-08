#!/usr/bin/env python3
"""Generate and verify a PCK COPY/ADD patch; publish it only after all checks."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from project.adapters.delta_pck import RESULT, SOURCE, apply_delta, make_minimality_plan, make_plan, sha


def compile_matcher(source_file, binary):
    """Build delta_match.cpp with the first available compiler (POSIX c++/g++/clang++, then MSVC cl)."""
    for compiler in ('c++', 'g++', 'clang++'):
        if shutil.which(compiler):
            subprocess.run([compiler, '-O3', '-std=c++17', '-Wall', '-Wextra', '-o', str(binary), str(source_file)], check=True)
            return
    if shutil.which('cl'):  # run from a "Developer PowerShell for VS" / vcvars64 shell
        subprocess.run(['cl', '/nologo', '/O2', '/std:c++17', '/EHsc', '/utf-8', '/W4', '/Fe:' + str(binary),
                        '/Fo:' + str(binary.parent) + os.sep, str(source_file)], check=True, cwd=binary.parent)
        return
    raise RuntimeError('C++17 컴파일러(c++/g++/clang++ 또는 MSVC cl)가 필요합니다')


def generate(source, candidate, output):
    source=Path(source).resolve(); candidate=Path(candidate).resolve(); output=Path(output).resolve()
    if output.exists():
        raise FileExistsError('기존 차분을 덮어쓸 수 없음')
    with tempfile.TemporaryDirectory(prefix='kpdif-',dir=output.parent) as folder:
        work=Path(folder); binary=work/('matcher.exe' if os.name=='nt' else 'matcher'); plan=work/'plan'; delta=work/'delta'; rebuilt=work/'reconstructed'; check_plan=work/'check-plan'
        compile_matcher(Path(__file__).with_name('delta_match.cpp'), binary)
        make_plan(source,candidate,plan)
        run=subprocess.run([str(binary),str(source),str(candidate),str(plan),str(delta)],check=True,capture_output=True,text=True,encoding='utf-8',errors='replace')
        statistics=json.loads(run.stdout)
        apply_delta(source,delta,rebuilt)
        make_minimality_plan(delta,check_plan)
        verify=subprocess.run([str(binary),str(source),str(candidate),str(check_plan),'unused','--verify-only'],check=True,capture_output=True,text=True,encoding='utf-8',errors='replace')
        minimum=json.loads(verify.stdout)
        if (sha(source), sha(candidate)) != (SOURCE, RESULT):
            raise ValueError('검사 중 원본 또는 후보 PCK 변경')
        os.link(delta,output)
        return {'delta_bytes':output.stat().st_size,'result_sha256_verified':True,'statistics':statistics,'minimality':minimum}


def main():
    parser=argparse.ArgumentParser(description='원본 PCK와 후보 PCK의 최소 COPY/ADD 차분 생성')
    parser.add_argument('source');parser.add_argument('candidate');parser.add_argument('output')
    args=parser.parse_args()
    print(json.dumps(generate(args.source,args.candidate,args.output),ensure_ascii=False))

if __name__=='__main__':
    main()
