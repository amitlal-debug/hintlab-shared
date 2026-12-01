contract Tradesman {

     
    function genericTransfer(address recipient, uint amount, bytes calldata payload) public {
        require(recipient.call.value(amount)(payload));
    }
}