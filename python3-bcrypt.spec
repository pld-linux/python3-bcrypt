#
# Conditional build:
%bcond_without	tests	# unit tests

%define		module	bcrypt
Summary:	Library for password hashing for your software and your servers
Summary(pl.UTF-8):	Biblioteka do tworzenia skrótów haseł dla programów i serwerów
Name:		python3-%{module}
Version:	5.0.0
Release:	1
License:	Apache v2.0
Group:		Libraries/Python
#Source0Download: https://pypi.org/simple/bcrypt/
Source0:	https://files.pythonhosted.org/packages/source/b/bcrypt/%{module}-%{version}.tar.gz
# Source0-md5:	14d72a6f3bc4ccca1dced205cc4e207e
# cd src/_bcrypt
# cargo vendor-filterer --platform='*-unknown-linux-*' --tier=2
Source1:	bcrypt-%{version}-vendor.tar.xz
# Source1-md5:	ae3bbc3f9876cafa7212bb5cfb9ec5c2
URL:		https://github.com/dstufft/bcrypt/
BuildRequires:	python3-build
BuildRequires:	python3-devel >= 1:3.8
BuildRequires:	python3-installer
BuildRequires:	python3-setuptools >= 1:42.0.0
BuildRequires:	python3-setuptools_rust >= 1.7.0
%if %{with tests}
BuildRequires:	python3-pytest >= 3.2.1
%endif
BuildRequires:	rpm-pythonprov
BuildRequires:	rpmbuild(macros) >= 2.050
BuildRequires:	rust >= 1.64.0
%{?rust_req}
Requires:	python3-modules >= 1:3.8
ExclusiveArch:	%{rust_arches}
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%description
This library should be compatible with py-bcrypt.

%description -l pl.UTF-8
Biblioteka powinna być zgodna z biblioteką py-bcrypt.

%prep
%setup -q -n %{module}-%{version}

cd src/_bcrypt
%{__tar} xf %{SOURCE1}

# use our offline registry
export CARGO_HOME="$(pwd)/.cargo"

mkdir -p "$CARGO_HOME"
cat >.cargo/config.toml <<EOF
[source.crates-io]
replace-with = 'vendored-sources'

[source.vendored-sources]
directory = '$PWD/vendor'
EOF

%build
export CARGO_HOME="$(pwd)/src/_bcrypt/.cargo"
export CARGO_OFFLINE=true
export CARGO_TERM_VERBOSE=true
%ifarch x32
export CARGO_BUILD_TARGET=x86_64-unknown-linux-gnux32
export PKG_CONFIG_ALLOW_CROSS=1
export PYO3_CROSS_LIB_DIR=%{_libdir}
%endif

%py3_build_pyproject

%if %{with tests}
%{__python3} -m zipfile -e build-3/*.whl build-3-test
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
PYTHONPATH=$(pwd)/build-3-test \
%{__python3} -m pytest tests
%endif

%install
rm -rf $RPM_BUILD_ROOT

export CARGO_HOME="$(pwd)/src/_bcrypt/.cargo"
export CARGO_OFFLINE=true
export CARGO_TERM_VERBOSE=true
%ifarch x32
export CARGO_BUILD_TARGET=x86_64-unknown-linux-gnux32
export PKG_CONFIG_ALLOW_CROSS=1
%endif

%py3_install_pyproject

%clean
rm -rf $RPM_BUILD_ROOT

%files
%defattr(644,root,root,755)
%doc README.rst
%dir %{py3_sitedir}/bcrypt
%{py3_sitedir}/bcrypt/_bcrypt.cpython-*.so
%{py3_sitedir}/bcrypt/*.py
%{py3_sitedir}/bcrypt/*.pyi
%{py3_sitedir}/bcrypt/py.typed
%{py3_sitedir}/bcrypt/__pycache__
%{py3_sitedir}/bcrypt-%{version}.dist-info
