contract Tradesman {

    address public owner;

     
    modifier onlyOwner {
        require(msg.sender == owner, "Only owner can call this function");
        _;
    }

     
    function genericTransfer(address recipient, uint amount, bytes calldata data) onlyOwner external {
         require(recipient.call.value(amount)(data), "Transfer failed");
    }
}