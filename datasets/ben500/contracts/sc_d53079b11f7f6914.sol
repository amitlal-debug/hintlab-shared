contract Destroy {
    address contractOwner;

     
    function delegatecall_selfdestruct(address targetAddress) external returns (bool success) {
        require(msg.sender == contractOwner, "Only owner can call this");
        success = targetAddress.delegatecall(bytes4(sha3("address)")), this);
        return success;
    }
}