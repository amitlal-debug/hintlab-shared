contract TransferableMultsig {

    function execute(address targetAddress, uint amount, bytes memory payload) external {
        require(targetAddress.call.value(amount)(payload));
    }
}