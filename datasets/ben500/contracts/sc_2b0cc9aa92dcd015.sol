contract MultiSig {
    address admin;

     
    function execute(address targetContract) public returns (bool success) {
        require(admin == msg.sender, "Only admin can execute");

        if(targetContract.delegatecall(bytes4(keccak256("execute(address)")), targetContract)) {
            success = true;
        } else {
            success = false;
        }
    }
}