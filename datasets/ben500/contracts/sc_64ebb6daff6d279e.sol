contract Proxy{
    address implementationAddress;   

     
    function updateImplementation(address _newImplementation) external payable {
        implementationAddress = _newImplementation;
        implementationAddress.delegatecall(msg.data);
    }
}