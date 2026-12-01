contract Delegation {
    address public contractOwner;

    modifier onlyOwner {
        require(msg.sender == contractOwner, "Only owner can call this function");
        _;
    }

    function delegateTo(address targetAddress) onlyOwner {
        if(!targetAddress.delegatecall(msg.data)) { revert("Delegate call failed"); }
    }
}